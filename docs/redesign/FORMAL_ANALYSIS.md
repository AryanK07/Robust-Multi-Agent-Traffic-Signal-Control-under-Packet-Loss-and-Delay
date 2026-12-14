# Outage Atlas technical note — Exact duration classes

14 December 2026 · [Research scope](PUBLICATION_ROADMAP.md) · [Related methods](PRIOR_ART.md) · [Executable checks](../../tests/test_duration.py)

**Result.** For a fixed start and fault mode, the durations that reproduce a given executed action history form one integer interval, possibly empty. Moreover, a rollout of the longest duration identifies every boundary between shorter duration classes and the first different action time for any pair of lengths. It does not give the subsequent queue trajectories of the other classes.

## 1. Contract and scope

Consider one block of $T$ ticks, $t=0,\ldots,T-1$. Fix the scenario, initial state, controller, exogenous inputs and random streams. Let $x_t$ include the physical plant, sender, permitted controller state, other signals and timers. Let $z_t=g_t(x_t)$ be the pre-decision sender sample. Transmission is on one link. Delivery occurs before the decision. The received count $v_t$ enters only through an accepted intervention $u_t=f_t(x_t,v_t)$, and $x_{t+1}=F_t(x_t,u_t)$. Thus equal past interventions imply equal current physical states. Channel history may differ between cases.

- Each tick generates a fresh, timestamped packet. The newest delivered generation wins, even at ties. The initial count is $z_{-1}=0$. A warm cache is obtained by including the healthy prefix in the trace.
- A case $(s,L,d)$ affects generations in $[s,s+L)$, with $0\le L\le M$, $0\le s$ and $s+M\le T$. Mode $d=0$ drops those packets. Integer $d>0$ delays each by $d$ ticks. All other packets arrive immediately. Length zero is healthy.
- The observed action is the **accepted** intervention, after eligibility. A Boolean suffices only if the action and physical state uniquely determine the timer target. A denied request must not set a persistent flag. Hidden changes in RNG consumption, per-packet rewards that alter the controller, acknowledgements and recurrent message processing require a new proof.
- Within a block, equivalence means identical time-indexed accepted actions over the entire horizon. This implies identical physical trajectories and physical outcome summaries under the contract. Equal total waiting alone cannot imply equivalence. Packet arrivals, ages and raw requests need not be equal.

The [public adapter](../../src/traffic_control/atlas/public_network.py) checks the timer after a write and subsequent phase progression. The cut and extend modes are separate blocks. The extension lockout follows elapsed time and nominal phase duration. A signal color alone does not encode its remaining timer.

## 2. Effective received sample

On any fixed physical trace, let $h_t=z_t$ and define the continued-fault sample $b_t$ for $t\ge s$ by

$$
b_t =
\begin{cases}
z_{s-1} & d=0,\\
z_{\max(s-1,t-d)} & d>0.
\end{cases}
$$

Outside $[s,s+L)$ the received sample is $h_t$. Inside it is $b_t$. Before onset the newest generation is current. In the window, the only possible newer generation than $s-1$ is the latest shifted packet that has already arrived. At recovery, generation $s+L$ is immediately newer than every outstanding delayed packet. Later stale arrivals cannot undo recovery. This argument includes $s=0$, $L=0$, delays longer than the burst and a final window ending exactly at $T$.

## 3. Inverting an arbitrary reference trace

Take a completed, possibly impaired, reference $R=(x_t,z_t,u_t)$. Evaluate all right-hand sides below on that reference. For fixed $s,d,M$, form

$$
H=\{t:f_t(x_t,h_t)\ne u_t\},\qquad
B=\{t\in[s,s+M):f_t(x_t,b_t)\ne u_t\}.
$$

**Proposition 1.** If $H$ has a tick outside $[s,s+M)$, no length matches. Otherwise the exact matching set is $[\ell,r]\cap\mathbb Z$, empty if $\ell>r$, with

$$
\ell=\max(\{0\}\cup\{t-s+1:t\in H\}),\qquad
r=\min(\{M\}\cup\{t-s:t\in B\}).
$$

**Proof.** Every healthy mismatch must be covered by the interruption, requiring $L\ge t-s+1$. Every continued-fault mismatch must be excluded, requiring $L\le t-s$. A mismatch under both choices produces incompatible bounds. These constraints are necessary because matching actions yield the recorded states by determinism. For sufficiency, start from the paired reset. If states agree through the current decision, all sender samples so far agree. Section 2 determines which of the two inputs is used. The bounds ensure this input reproduces the recorded intervention, which fixes the next physical state. Induction covers the horizon. The argument never assumes that a trajectory remains equal after a different action.

The [direct implementation](../../src/traffic_control/atlas/partition.py) intersects these bounds. The [indexed scan](../../src/traffic_control/atlas/indexed.py) retains just the first and last healthy mismatch and stops at the first continued-fault failure. A sparse requested grid intersects the integer interval with its requested lengths.

## 4. All class boundaries from one longest rollout

**Proposition 2.** Fix $s,d$ and simulate length $M$. On this one rollout define

$$
K=\{k:0\le k<M,\quad f_{s+k}(x_{s+k},z_{s+k})\ne u_{s+k}\}.
$$

For any lengths $0\le a<b\le M$, the two action histories are equal exactly when $K\cap[a,b)$ is empty. Otherwise the first different action is at $s+\min(K\cap[a,b))$. There are exactly $1+|K|$ classes within this onset and mode. A cut $k$ separates lengths $k$ and $k+1$.

**Proof.** The two cases and the longest case have the same history up to the beginning of tick $s+a$. Until $s+b$, the longer of the pair follows the longest rollout, while the shorter receives fresh packets. Before the first cut their actions agree, so the shorter case still has the same physical state and sender samples. At a cut the two decisions differ by definition. If no cut occurs, the cases agree until $s+b$, after which both are healthy and any residual late packet loses to a newer one. Their remaining actions agree by induction. Once any two histories differ at one tick, later convergence cannot make the complete histories equal. Adjacent cuts therefore partition all lengths into maximal runs. This proof requires first-difference reasoning even if the system feeds earlier decisions back into future counts.

**Worked archived example.** For Ingolstadt, offset 300, seed 94101, loss starting at controlled tick 105, the [checked record](duration_check.json) gives cuts 3, 8 and 9. The four duration classes are 0–3, 4–8, 9 and 10. Lengths 4 and 10 first differ at tick 113. Lengths 4 and 8 never differ in accepted actions. The sample comparison here uses fresh input at the state of the longest rollout. It is not the state of a separate healthy simulation.

**Use and limit.** A sorted cut list answers a first-difference query by finding the first cut at or above $a$ and testing whether it is below $b$. It does not predict the shorter branch after a difference, identify all cross-onset merges, or imply that longer faults cause more congestion. Running a longest rollout for every onset and mode can be more expensive than the existing global grouping. This is a diagnostic and a characterization, not a replacement for the measured runners.

## 5. Compact matching for threshold decisions

Write $q$ for the recorded difference of the two input scores, already scaled where the adapter does so. Eligible cut requests use $v>q$, while extend requests use $v<q$. Counts are integers. Intersect each entry below with the count domain.

|Mode|Recorded intervention|Recorded hold|
|---|---|---|
|Cut|$[q+1,\infty)$|$(-\infty,q]$|
|Extend|$(-\infty,q-1]$|$[q,\infty)$|

An ineligible hold accepts every count. An ineligible intervention is inconsistent. Equality preserves the hold. These ranges are a property of the implemented comparisons. Propositions 1 and 2 allow more general deterministic decisions.

The [range implementation](../../src/traffic_control/atlas/ranges.py) stores intersections in a segment tree. A subtree is compatible with a constant count exactly when its intersection contains that count. Skip compatible subtrees in the suffix beginning at $s$, then descend left first at the first incompatible node. Let $p$ be the first incompatible tick for $z_{s-1}$, clipped at $s+M$. Loss uses $p$ directly. For $0<d<M$, the shifted stream begins at $s+d$. If $p<s+d$, use $p$. Otherwise use the next mismatch for $z_{t-d}$ from $s+d$ onward, clipped at $s+M$. The equality case must use the shifted test. A backward suffix scan per relevant delay supplies these next indices. For $d\ge M$ there is no shifted portion inside the candidate window. Subtract $s$ from the clipped failure time to get $r$ in Proposition 1.

## 6. Cost model and worst case

Assume constant-time integer comparisons and expected constant-time hash operations. Use $S$ starts, $D$ modes including loss, $D'$ positive delays smaller than $M$, and $N=SDM$ positive windows on a dense grid. Let $C$ count distinct executed histories including healthy. Costs below exclude plant simulation unless stated.

|Operation|Time|Space including the stated output|
|---|---|---|
|Direct inversion of one start and mode on a supplied trace|$O(T)$|$O(1)$ extra|
|Healthy mismatch index and shared-prefix scans, all compact bounds|$O(T+SDM)$|$O(T+SD)$|
|Tree, healthy mismatch index and shifted suffixes|$O(T(1+D'))$|$O(T(1+D'))$|
|Tree queries after construction, all compact bounds|$O(S\log(T+1)+SD)$|$O(SD)$ for the bounds|
|Longest-rollout cuts for one fixed start and mode|$O(M)$ on the relevant slice, $O(T)$ with the implemented whole-trace checks|$O(1+|K|)$ output|
|First-difference lookup in sorted cuts|$O(\log(2+|K|))$|$O(1)$ extra|
|Explicit dense case map of representative labels|$\Theta(N)$ to emit the entries|$\Theta(N)$|

**Full simulation and reporting.** Proposition 1 removes exactly the matching class of a representative from the pending set. A new uncovered representative therefore represents a distinct class, and the finite loop terminates after $C$ simulations. This is an equality for this algorithm, not a universal lower bound. It does not imply that every start or mode is independent. For instance, loss and every $d\ge L$ give identical received generations for length $L$.

For the [measured grouping routine](../../src/traffic_control/atlas/warm_compare.py), let $P_j$ be pending cases before representative $j$, $F_j$ its reset, simulation and observation time, $I_j$ its complete compact matching cost, and $B$ the encoded report size in bytes. Expected time is bounded by the sum of $F_j+I_j+P_j$ plus $O(N+(N+CSD)\log(N+CSD+2)+B)$ for the map and sorted JSON output, treating key comparisons as unit cost. The pending scan can reach $O(CN)$ in aggregate. The implementation retains $C$ traces and their certificates, the case map, transient indices and encoded data. Space is $O(CT+CSD+N+T(1+D')+B)$ under fixed-size observation records. Repeated full action strings alone can cost $\Theta(NT)$ bytes. Simulator memory and simulator diagnostic files are separate. Compact query speed is not total speed.

**Constructive no-reuse case.** Use one loss mode and an abstract always-eligible cut rule with $q_t=t$ and $z_t=t+1$. Healthy always acts. During loss the held value is $s$ (zero at onset zero), which never exceeds $t$ in the window. The exact zero-action segment identifies its start and duration. Hence $C=N+1$ and one-at-a-time removal makes the pending scan quadratic. This example is a worst case for the abstract interface. A physical signal enforcing cooldown need not attain it.

## 7. A falsifying example outside the contract

At ticks 0 and 1, lock the signal and toggle a hidden bit whenever the received count is positive. Start with the bit clear and generate samples 1, 1, 0. At tick 2 act if the bit is set. Loss at start zero with lengths 0, 1 and 2 produces respectively two, one and zero toggles. Lengths 0 and 2 agree while 1 differs. This matching set has a hole. Ignoring the hidden bit would incorrectly certify the entire interval. A timer-only observation cannot establish the absence of such state. Unsupported controllers must use full replay or a separately justified model.

## 8. Evidence and reproducibility

The [tests](../../tests/test_duration.py) exercise closed-loop feedback with an event calendar, no reuse, an unsupported latch, endpoint validation and an independent reconstruction of all adjacent boundaries from published action strings. The [offline checker](../../scripts/check_duration.py) uses the existing inventory checks, reconstructs delivery slots and validates recorded actions. For prediction it uses only the longest trace per fixed start and mode. The remaining exhaustive sequences provide the comparison labels. The length-zero reference is shared. No simulator or timing study is rerun.

```powershell
python -m pytest -q tests/test_duration.py tests/test_atlas.py tests/test_ranges.py
python scripts/check_duration.py results/outage_atlas/warm_ref_001 results/outage_atlas/transfer_001 --export results/outage_atlas/duration_new.json
```

The first command works from the repository with the research dependencies. The second also requires the local raw reference directories or regenerated studies. Choose an unused export path. The [retrospective check](duration_check.json) found zero first-difference discrepancies over 59,400 operating-study pairs and 79,200 transfer-study pairs. Only 51 of 1,080 operating groups and 34 of 1,440 transfer groups had multiple classes. Of 138,600 pairs, 2,136 had different histories. Each group reuses the same eleven lengths, 0 through 10. Neither pairs nor groups are independent samples. This analysis was developed after observing the original studies and provides no new traffic measurements or evidence of literature priority.
