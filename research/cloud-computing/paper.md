# Cloud Computing Research

*When can work begin?*

A computer has two processors free and no memory to spare. A second has two GiB free and both its processors occupied. A scheduler sees only the sum. It admits a job requiring two processors and two GiB. Where shall it run?

Move the free memory to the first computer. The sum has stayed the same. The answer has changed.

A cloud presents a great many computers as a single service. We ask which distinctions the service must retain if it is to decide when work can begin.

## § 1. What a measurement describes

Call something *work* if it makes a demand upon the cloud. This includes the work of running the cloud itself. An operator may ask for a copy of a disk and later ask for proof that the copy can be read back. Serving the first request consumes resources. Testing the copy consumes them again. A plan which omits the second operation has made the first one appear cheaper.

We need a way to name what has been supplied. Consider a processor executing an instruction inside a container in a virtual machine. The host can report its time. The guest can report it. The container can report it. At most one processor was occupied by that instruction. Additional time spent running the virtual machine must have a place of its own in the account.

Count supply once at its physical source. Use the reports from inside to say where the supply went. If we learn only that a guest has become idle, we have yet to learn whether its memory can be given to a neighbour.

We shall first assume that the work must run on one machine. We shall assume that the requirements and available amounts are known for the interval in question. We shall later remove the assumption that we know how long the interval lasts.

*The same work may be visible at several levels. Counting a new view of it must leave the available supply unchanged.*

## § 2. The addition of free amounts

Let $E$ contain the machines that can perform the operation. It may matter where a volume is attached, which binary was built or how long a transfer will take. A program compiled for a different processor may have a satisfactory translation. The cost of that translation belongs to the measurement on that machine.

For a moment let each eligible machine use a common unit of processing capacity. Write $f_h$ for the free amounts on machine $h$ after existing obligations, and $q$ for the request. Each comparison is made separately for processor and memory. To place the work we require

$$\exists h\in E\quad q\leq f_h.$$

It follows that $q\leq\sum_{h\in E} f_h$. The latter inequality in turn implies $q\leq\sum_h f_h$. The opening example disproves the first converse. For the second, put everything needed on the only machine that cannot run the program.

How often can the distinction arise in a small example? Give each of the two computers any whole amount from zero to four of each resource. Count the possible descriptions of the pair once each. Keep the original request. On either axis a pair fails the sum test only at $(0,0)$, $(1,0)$ or $(0,1)$. There remain $22$ choices per axis, making $484$ pairs of machine descriptions which pass both sums.

A particular machine can perform the job in $3\times3=9$ of its $25$ states. It cannot do so in the other $16$. When both machines are eligible, at least one can perform it in $25^2-16^2=369$ states.

*In 115 of the 484 states which pass both sums, no placement exists.* These are counts in a constructed space. An operating cloud may visit some states often and others never.

When speeds differ, replace $q$ by a demand $q_h$ measured on the machine in question. When an operation can be divided, describe the parts, the path between them and the work of joining their results. A successful division changes the opening problem. It may also move the limiting resource to the network.[^graphene]

## § 3. The return of capacity

Suppose a running guest agrees to give back one GiB. A waiting operation needs two. One is already free. At the instant of the request there is still only one available. A later reading may show that the guest has released the memory. The allocator must also be able to assign it again. Firecracker makes the distinction between the target and the observed size of its balloon explicit.[^balloon]

The opposite mistake occurs when two observers each see the last free place. Each is right that its own request fits. If the first claim is $q$ and the other $r$, the second must be tested against the remainder. For a successful first claim,

$$r\leq f_h-q \quad\Longleftrightarrow\quad q+r\leq f_h.$$

No sampling frequency settles which observer made the first claim. Some authority must put the claims in order. A list of possible placements can be out of date by the time one is chosen.[^placement]

A service may lend processor time while retaining the right to use it again. Whether the loan is possible depends on how soon that service can need the time and how long the borrower takes to yield. A write in progress may be impossible to interrupt. If the return time has no known upper bound, we cannot make a firm promise on the strength of the loan.

*An agreement to return capacity and the observation that it is available are separate events.*

## § 4. The earliest possible finish

A finite set of tasks makes the limit particularly plain. Take $N$ tasks, all submitted at the start, whose durations add to $W$. Each occupies one of $P>0$ identical workers until it finishes. A worker needs $g$ seconds between tasks. Let $S$ be the duration of the longest chain of tasks that have to follow one another. This is the distinction between work and span in parallel computation.[^cilk]

If a worker takes $k>0$ tasks, it must spend $(k-1)g$ seconds between them. At most $P$ tasks can be first. Thus for whole seconds the last finish $T$ satisfies

$$T\geq\max\left(S,\left\lceil\frac{W+\max(0,N-P)g}{P}\right\rceil\right).$$

Consider five independent tasks lasting $2,2,2,3,3$ seconds. On two workers the total of twelve seconds gives a lower bound of six when reuse is immediate. Give the three short tasks to one worker and the two longer ones to the other. Both finish at six. Put a second between tasks on each worker. The same assignment finishes at eight and seven. The bound is now eight, so no different order can finish sooner.

Is the lower bound always enough? Give the same two workers three tasks of two seconds each, with instant reuse. The bound gives three seconds. One worker must run at least two tasks. It needs four.

*The inequality rules out an earlier finish. An assignment that attains it proves that the proposed finish is possible.*

## § 5. Work without a last task

A cloud providing a continuous service has no last task. Choose an interval and record the obligations at its start. Count arrivals, work carried in, successful outcomes, failures and work carried out. If a request is still in progress, the resources already spent on it remain charged. If an unsuccessful attempt leads to another, count the cost of both and the outcome once.

Take any set of physical providers. In any interval the service consumed there by work confined to that set, plus the service consumed there by everything else, cannot exceed the service the set could deliver. For processor time, integrate over the interval. For a resident allocation of memory, test the amount present at each instant as well. A short excess can disappear in the integral. For a transfer, check the shared links on its path. For a stored object, keep counting the occupied space long after the write has ended.

One may move the boundary of the set. Put it around an entire cloud, a group of compatible processors, one storage controller or a network link. An obligation which can be met only inside a boundary must fit inside it. A single export may consume service at several such boundaries. Never add their capacities together to obtain a number of interchangeable workers.

For example, consider a stream of writes which must be copied to a second site before acknowledgement. Over an interval, the data awaiting transfer at the end equal the data waiting at the start, plus new data, less data successfully transferred. Assume that no data are discarded, merged or compressed. If new data keep arriving faster than the link can carry them, the backlog must grow. Adding idle processors cannot change that conclusion. Introducing compression changes an assumption and gives us a new question. Can the processors reduce the number of bytes in time?

The units of useful work also differ. For a request one can observe a correct reply before its deadline. For a backup one can observe a successful restore of sufficiently recent data. For a standby one can test whether service continues after a specified loss. A quiet standby can be doing exactly what was promised.

## § 6. What a queue tells us

Observe an operation from the first instant its prerequisites hold. If it waits, look for a permissible way to start it while keeping the other promises. If there is one, record the missed start. Otherwise state the constraint that prevents it, or record which observation is missing. To establish that the wait was necessary, one must also ask whether a different earlier decision could have left a place free.

A cloud can have idle processors while every permitted copy of a needed device is occupied. It can also keep every processor busy repeating a failed calculation. Neither observation tells us whether another useful result could have been obtained.

A way to test the account is to keep the requests, deadlines and permitted machines fixed. Change only the description through which the allocator sees a resource. If adding an observer changes the work admitted, look for a duplicated count. Then make a real change, such as releasing memory, and measure the earliest safe start again.

*The practical question is how much waiting survives when every admissible arrangement has been considered.* For the small examples we can answer it by inspection. For a running cloud even the set of admissible arrangements must be established by observation.

[^graphene]: Grandl and colleagues, [GRAPHENE](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/grandl_graphene), on packing tasks with dependencies.
[^balloon]: Firecracker, [Memory ballooning](https://github.com/firecracker-microvm/firecracker/blob/main/docs/ballooning.md), on the guest's response to a change in target.
[^placement]: OpenStack, [Placement usage](https://docs.openstack.org/placement/latest/user/index.html), on candidates and allocation claims.
[^cilk]: MIT, [The Cilk runtime system](https://cilk.mit.edu/runtime/), on work and span. Here we charge a fixed time for worker reuse.
