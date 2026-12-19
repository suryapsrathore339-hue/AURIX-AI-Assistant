"""Measure policy selection and composition with synthetic trusted events."""
from statistics import median
from time import perf_counter_ns
from aurix.personalization import PersonalityEngine, UserProfile, Situation, select_policy

def main():
    profile=UserProfile(address="contextual",language="hinglish",tone="friendly",
                        humor="adaptive",detail="adaptive",proactive="contextual",
                        relationship="executive",correction="constructive")
    events=[Situation(kind=kind) for kind in ("greeting","casual","technical","success","failure","correction","permission","warning","critical")]
    now=[0.0]
    engine=PersonalityEngine(clock=lambda:now[0])
    base="Synthetic verified response."
    timings={"Policy selection":[],"Response composition":[]}
    for i in range(10100):
        situation=events[i%len(events)]
        now[0]+=30
        start=perf_counter_ns()
        policy=select_policy(profile,situation)
        elapsed=perf_counter_ns()-start
        start=perf_counter_ns()
        result=engine.compose(base,profile,situation)
        elapsed2=perf_counter_ns()-start
        assert base in result.text and result.policy==policy
        if policy.direct:
            assert result.text==base and not result.humor_used
        if i>=100:
            timings["Policy selection"].append(elapsed/1e6)
            timings["Response composition"].append(elapsed2/1e6)
    for name,samples in timings.items():
        samples.sort()
        print(f"{name}: median={median(samples):.6f} ms P95={samples[9499]:.6f} ms max={max(samples):.6f} ms")
    print("Samples per operation: 10000. Safety precedence and content preservation: PASS")

if __name__=="__main__":
    main()
