"""Local evidence for one exact act. The owner supplies the decision."""
from threading import Lock


class View:
    def __init__(self, act, owner_permission):
        if type(owner_permission) is not bool:
            raise ValueError('missing decision')
        self._lock = Lock()
        self._act = act
        self._owner_permission = owner_permission
        self._revision = 1
        self._reports = {}

    def replace_by_owner(self, owner_permission):
        if type(owner_permission) is not bool:
            raise ValueError('missing decision')
        with self._lock:
            self._revision += 1
            self._owner_permission = owner_permission
            self._reports.clear()
            return self._revision

    def observe(self, act, revision, observer, agrees):
        if type(agrees) is not bool or type(revision) is not int:
            raise ValueError('invalid report')
        with self._lock:
            if act != self._act or revision != self._revision:
                return False
            if observer not in ('target','preservation'):
                return False
            self._reports[observer] = self._reports.get(observer, True) and agrees
            return True

    def snapshot(self):
        with self._lock:
            ready = (self._owner_permission and len(self._reports) == 2
                     and all(self._reports.values()))
            return self._revision, ready, dict(self._reports)
