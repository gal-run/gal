# SPDX-License-Identifier: Apache-2.0
"""One contact for human decisions. Independent workers pull from a bounded queue.

The host owns admission, durable storage and the trusted path for replies.
Neither a recommendation nor a task result is evidence of a person's answer.
"""
from dataclasses import dataclass
import hashlib
import json
import threading


def count(n, minimum=0):
    if type(n) is not int or n < minimum:
        raise ValueError('invalid count')
    return n


def label(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError('expected nonempty printable text')
    return value


@dataclass(frozen=True)
class Policy:
    workers: int = 4
    questions: int = 4
    pause: bool = False
    review: bool = False
    group: bool = True

    def __post_init__(self):
        count(self.workers, 1)
        count(self.questions, 1)
        if any(type(b) is not bool for b in (self.pause, self.review, self.group)):
            raise ValueError('expected boolean controls')

    def places(self, busy=0, pending=0, closed=False):
        count(busy)
        count(pending)
        if type(closed) is not bool:
            raise ValueError('expected a boolean stop signal')
        serial = self.pause or self.review
        threshold = 1 if serial else self.questions
        if closed or pending >= threshold:
            return 0
        return max(0, (1 if serial else self.workers) - busy)


@dataclass(frozen=True)
class Question:
    title: str
    facts: str
    recommendation: str
    options: tuple = ()

    def __post_init__(self):
        for value in (self.title, self.facts, self.recommendation):
            label(value)
        if not isinstance(self.options, tuple):
            raise ValueError('choices must be an ordered tuple')
        for option in self.options:
            label(option)
        if len(set(self.options)) != len(self.options):
            raise ValueError('duplicate option')
        if self.options and self.recommendation not in self.options:
            raise ValueError('suggestion must be among the options')

    def identity(self, scope, owner, group):
        fields = [label(scope), self.title, self.facts, self.options, None if group else label(owner)]
        return hashlib.sha256(json.dumps(fields, ensure_ascii=True).encode()).hexdigest()


def disposition(scope, ident, reply, *, from_lead):
    """Check a host-supplied reply. The host establishes its origin independently."""
    if (from_lead is not True or not isinstance(reply, dict)
            or set(reply) != {'scope', 'id', 'refused', 'answer'}
            or label(scope) != reply['scope'] or label(ident) != reply['id']):
        return 'waiting'
    if reply['refused'] is True and reply['answer'] is None:
        return 'refused'
    if reply['refused'] is False and isinstance(reply['answer'], str) and reply['answer'].strip():
        return 'ready'
    return 'waiting'


def decisions(scope, groups, replies, *, from_lead):
    """Resolve all owners in a batch at once. Invalid updates have no partial effect."""
    by_id = {item['id']: item for item in groups}
    if len(by_id) != len(groups):
        raise ValueError('duplicate decision')
    received, tasks = {}, {}
    for reply in replies:
        key = reply.get('id') if isinstance(reply, dict) else None
        if not isinstance(key, str) or key not in by_id or key in received:
            raise ValueError('unknown or duplicate reply')
        state = disposition(scope, key, reply, from_lead=from_lead)
        if state == 'waiting':
            raise ValueError('unverified, stale or incomplete reply')
        options = by_id[key]['options']
        if state == 'ready' and options and reply['answer'] not in options:
            raise ValueError('invalid option')
        received[key] = state
    for key, item in by_id.items():
        for task in item['owners']:
            if task in tasks:
                raise ValueError('more than one open decision for a task')
            tasks[task] = received.get(key, 'waiting')
    return tasks


class Queue:
    """An atomic in-process queue. Register only tasks whose dependencies are met.

    The host supplies a stop signal and optionally saves snapshots under the lock.
    A worker has at most one active claim. The result awaits review by the lead.
    """
    def __init__(self, scope, policy, *, cancelled=lambda: False, publish=None):
        self.scope, self.policy = label(scope), policy
        self._cancelled, self._publish = cancelled, publish
        self._lock = threading.Lock()
        self._tasks, self._active, self._groups = {}, {}, {}
        self._closed = False

    def _snapshot(self):
        questions = [{**value, 'options': list(value['options']), 'owners': dict(sorted(value['owners'].items()))}
                     for _, value in sorted(self._groups.items())]
        return {'tasks': self._tasks.copy(), 'claims': self._active.copy(), 'questions': questions}

    def inspect(self):
        with self._lock:
            return self._snapshot()

    def _save(self):
        if self._publish:
            try:
                self._publish(self._snapshot())
            except Exception:
                self._closed = True
                raise

    def register(self, names):
        with self._lock:
            names = [label(n) for n in names]
            if len(set(names)) != len(names) or any(n in self._tasks for n in names):
                raise ValueError('duplicate task')
            self._tasks.update(dict.fromkeys(names, 'ready'))
            self._save()

    def take(self, worker):
        with self._lock:
            label(worker)
            self._closed |= bool(self._cancelled())
            if worker in self._active or not self.policy.places(len(self._active), len(self._groups), self._closed):
                return None
            task = next((n for n, state in self._tasks.items() if state == 'ready'), None)
            if task is not None:
                self._tasks[task] = 'running'
                self._active[worker] = task
                self._save()
            return task

    def finish(self, worker, task, *, question=None, failed=False):
        with self._lock:
            if task is None or self._active.get(worker) != task:
                raise ValueError('no matching claim')
            if type(failed) is not bool or (question is not None and not isinstance(question, Question)):
                raise ValueError('invalid completion')
            if self._cancelled():
                result, self._closed = 'cancelled', True
            elif failed:
                result, self._closed = 'failed', True
            elif question is not None:
                key = question.identity(self.scope, task, self.policy.group)
                item = self._groups.setdefault(key, dict(id=key, question=question.title, facts=question.facts,
                                                         options=question.options, owners={}))
                item['owners'][task] = question.recommendation
                result = 'needs_input'
            else:
                result = 'done'
            del self._active[worker]
            self._tasks[task] = result
            self._save()
            return result
