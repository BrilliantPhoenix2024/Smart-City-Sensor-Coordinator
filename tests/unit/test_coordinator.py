"""Deterministic FSM v1.0 examples and boundary/fence tests; not a model checker."""

import math
from dataclasses import FrozenInstanceError, replace

import pytest

from smart_city.coordinator.core import CoordinatorCore
from smart_city.coordinator.messages import (
    Candidate,
    Event,
    Freshness,
    Kind,
    OperationKey,
    Outcome,
    State,
)
from smart_city.coordinator.policy import SENSORS, demo_policy
from smart_city.sensors.protocol import UNITS, Reading

EPOCH = "0123456789abcdef0123456789abcdef"


class Clock:
    def __init__(self, value=-10):
        self.value = value
        self.final = None

    def __call__(self):
        if self.final is not None:
            value, self.final = self.value, None
            self.value = value + 1
            return value
        return self.value


def initialized():
    clock = Clock()
    core = CoordinatorCore(clock=clock, delta=10, window=8, epoch=EPOCH)
    assert core.consider(Event(Kind.INIT_OK, attempt=0)).id == "T01"
    clock.value = 0
    core.advance()
    return clock, core


def reading(sensor="traffic", slot=0, value=12, **changes):
    return replace(Reading(EPOCH, slot, sensor, slot, value, UNITS[sensor]), **changes)


def inputs(core, slot=0, omit=(), values=(12, 12, 60)):
    for sensor, value in zip(SENSORS, values, strict=True):
        if sensor not in omit:
            assert core.consider(reading(sensor, slot, value)).id == "T05"


def evaluate(core, *, failed=False, candidate=None):
    state = core.inspect()
    key = state.evaluation
    value = candidate or demo_policy(tuple(x.value for x in state.frozen))
    return core.consider(
        Event(
            Kind.EVAL_FAIL if failed else Kind.EVAL_OK,
            EPOCH,
            state.observation.slot,
            key,
            value=value,
            source="evaluation",
        )
    )


def publish_event(core, kind=Kind.PUB_OK):
    key = core.inspect().publication
    return Event(kind, EPOCH, core.inspect().observation.slot, key)


def pending():
    clock, core = initialized()
    inputs(core)
    clock.value = 8
    core.advance()
    assert core.inspect().observation.state == State.COMPUTING
    assert evaluate(core).id == "T11"
    return clock, core


def semantic(core):
    s = core.inspect()
    return (
        s.observation.state,
        s.observation.session,
        s.observation.slot,
        s.observation.open,
        s.observation.ready,
        s.observation.misses,
        s.observation.snapshot,
        s.frozen,
        s.results,
        s.receipts,
        s.evaluation,
        s.publication,
        s.commits,
    )


def test_nominal_trace_and_distinct_immutable_result_receipt_snapshot():
    clock, core = pending()
    before = core.inspect()
    assert before.results[0].candidate.city_condition == "NORMAL"
    assert before.receipts[0].outcome == Outcome.PENDING
    assert before.observation.snapshot is None
    assert core.consider(publish_event(core)).id == "T15"
    after = core.inspect()
    assert after.results[0] is before.results[0]
    assert after.observation.state == State.COLLECTING
    assert after.receipts[0].outcome == Outcome.SUCCEEDED and after.commits == 1
    assert after.observation.snapshot.slot == 0
    assert after.observation.snapshot_is_current
    assert [t.id for t in after.transitions] == [
        "T01",
        "T04",
        "T05",
        "T05",
        "T05",
        "T08",
        "T11",
        "T15",
    ]
    with pytest.raises(FrozenInstanceError):
        after.results[0].eligible = False
    clock.value = 10
    assert not core.view().snapshot_is_current
    assert core.view().snapshot_age_slots == 1


def test_startup_failure_retry_and_no_missed_slots_before_success():
    clock = Clock(0)
    core = CoordinatorCore(clock=clock, epoch=EPOCH)
    assert core.consider(Event(Kind.RETRY)).id == "T90"
    assert core.consider(Event(Kind.READINESS, EPOCH, value=True)).id == "T90"
    assert core.consider(Event(Kind.INIT_FAIL, attempt=0)).id == "T02"
    clock.value = 100
    assert not core.inspect().results and core.view().misses == (0, 0, 0)
    assert core.consider(Event(Kind.RETRY)).id == "T03"
    assert core.consider(Event(Kind.INIT_OK, attempt=0)).id == "T90"
    assert core.consider(Event(Kind.INIT_OK, attempt=1)).id == "T01"
    assert core.view().session.origin == 101 and core.view().slot is None
    assert core.consider(Event(Kind.INIT_OK, attempt=1)).id == "T90"


def test_first_second_continued_miss_and_recovery_only_after_t15():
    clock, core = pending()
    core.consider(publish_event(core))
    for slot, expected in [(1, "T06"), (2, "T07"), (3, "T10")]:
        clock.value = slot * 10
        core.advance()
        inputs(core, slot, omit=("air_quality",))
        clock.value += 8
        core.advance()
        state = core.inspect()
        assert state.transitions[-1].id == expected
        assert state.observation.misses == (0, slot, 0)
        result = state.results[-1]
        air = result.diagnostics[1]
        assert air.status == "STALE" and air.age_slots == slot
        assert air.elapsed_at_cutoff == slot * 10 + 8
        assert result.inputs[1].value is None and not result.eligible
        assert state.receipts[-1].outcome == Outcome.SUPPRESSED
        assert state.observation.snapshot.slot == 0
    clock.value = 40
    core.advance()
    inputs(core, 4)
    clock.value = 48
    core.advance()
    assert core.view().health == "RECOVERING"
    assert core.view().misses == (0, 0, 0)
    evaluate(core)
    assert core.view().health == "RECOVERING"
    core.consider(publish_event(core))
    assert core.view().health == "OK" and not core.view().recovery_pending


def test_alternating_misses_reset_independently_and_no_previous_value_is_unknown():
    clock, core = initialized()
    for slot, missing, counters in [
        (0, "air_quality", (0, 1, 0)),
        (1, "noise", (0, 0, 1)),
        (2, "air_quality", (0, 1, 0)),
        (3, "air_quality", (0, 2, 0)),
    ]:
        clock.value = slot * 10
        core.advance()
        inputs(core, slot, omit=(missing,))
        clock.value += 8
        core.advance()
        state = core.inspect()
        assert state.observation.misses == counters
        if slot == 0:
            assert state.results[0].diagnostics[1].status == "UNKNOWN"
            assert state.results[0].diagnostics[1].last_value is None
        assert state.observation.state == (State.DEGRADED if slot == 3 else State.COLLECTING)


@pytest.mark.parametrize("conflict", [False, True])
def test_canonical_duplicates_and_absorbing_conflict_ignore_sequence(conflict):
    clock, core = initialized()
    inputs(core)
    assert core.consider(reading(value=12.0, sequence=99)).id == "T05"
    if conflict:
        core.consider(reading(value=13))
        core.consider(reading(value=12))
    assert core.view().open  # All three readings never close early.
    clock.value = 8
    core.advance()
    state = core.inspect()
    assert state.frozen[0].freshness == (Freshness.CONFLICT if conflict else Freshness.FRESH)
    assert state.observation.misses == ((1, 0, 0) if conflict else (0, 0, 0))
    assert state.observation.state == (State.COLLECTING if conflict else State.COMPUTING)


@pytest.mark.parametrize(
    "bad",
    [
        None,
        b"{}",
        {},
        Event("BOGUS"),
        reading(value=True),
        reading(value=float("nan")),
        reading(value=1.5),
        reading(unit="dB"),
        reading(epoch="f" * 32),
        reading(slot=1),
        replace(reading(), sensor_id="unknown"),
        reading(sequence=-1),
    ],
)
def test_malformed_wrong_epoch_and_future_inputs_do_not_mutate_context(bad):
    clock, core = initialized()
    before = semantic(core)
    assert core.consider(bad).id == "T90"
    assert semantic(core) == before
    assert core.consider(reading()).id == "T05"
    inputs(core, omit=("traffic",))
    clock.value = 8
    core.advance()
    assert all(x.freshness == Freshness.FRESH for x in core.inspect().frozen)


@pytest.mark.parametrize("offset,accepted", [(-1, True), (0, False), (1, False)])
def test_reading_admission_at_cutoff_uses_owner_consideration_time(offset, accepted):
    clock, core = initialized()
    inputs(core, omit=("traffic",))
    clock.value = math.nextafter(8, -math.inf) if offset < 0 else (8 if offset == 0 else 8.001)
    assert core.consider(reading()).id == ("T05" if accepted else "T90")
    clock.value = max(clock.value, 8)
    core.advance()
    assert core.inspect().observation.state == (State.COMPUTING if accepted else State.COLLECTING)


def test_due_cutoff_before_same_time_readiness_and_unready_complete_paths():
    clock, core = initialized()
    inputs(core)
    clock.value = 8
    assert core.consider(Event(Kind.READINESS, EPOCH, value=False)).id == "T18"
    assert core.inspect().transitions[-2].id == "T08"
    assert evaluate(core).id == "T12"
    assert core.inspect().results[-1].evaluation == "READY"
    clock.value = 10
    core.advance()
    inputs(core, 1)
    clock.value = 18
    core.advance()
    assert core.inspect().transitions[-1].id == "T09"
    assert core.inspect().results[-1].evaluation == "NOT_RUN"
    assert core.view().misses == (0, 0, 0)
    core.consider(Event(Kind.READINESS, EPOCH, value=True))
    assert core.view().state == State.DEGRADED


@pytest.mark.parametrize("failed", [False, True])
def test_evaluation_failure_or_expiry_does_not_increment_fresh_miss_counters(failed):
    clock, core = initialized()
    inputs(core)
    clock.value = 8
    core.advance()
    key = core.inspect().evaluation
    if failed:
        assert evaluate(core, failed=True).id == "T13"
    else:
        clock.value = 10
        core.advance()
        assert [x.id for x in core.inspect().transitions[-2:]] == ["T14", "T04"]
        assert core.consider(Event(Kind.EVAL_FAIL, EPOCH, 0, key, source="evaluation")).id == "T90"
    state = core.inspect()
    assert state.results[0].evaluation == "ERROR"
    assert state.observation.misses == (0, 0, 0) and not state.observation.ready


@pytest.mark.parametrize("kind", [Kind.PUB_FAIL, Kind.CANCEL])
def test_publication_failure_cancel_before_commit_and_late_commit_fenced(kind):
    _clock, core = pending()
    commit = publish_event(core)
    result = core.inspect().results[0]
    assert core.consider(replace(commit, kind=kind)).id == "T16"
    assert core.inspect().receipts[0].outcome == Outcome.FAILED
    core.consider(Event(Kind.READINESS, EPOCH, value=True))
    assert core.consider(commit).id == "T90"
    assert core.inspect().results[0] is result
    assert core.view().snapshot is None and core.view().state == State.DEGRADED


def test_readiness_blocks_live_commit_but_does_not_cancel_or_retry_attempt():
    _clock, core = pending()
    commit = publish_event(core)
    key = commit.operation
    core.consider(Event(Kind.READINESS, EPOCH, value=False))
    assert core.consider(commit).id == "T90"
    assert core.inspect().publication == key
    core.consider(Event(Kind.READINESS, EPOCH, value=True))
    assert core.consider(commit).id == "T15"
    before = semantic(core)
    assert core.consider(replace(commit, kind=Kind.CANCEL)).id == "T90"
    assert core.consider(commit).id == "T90"
    assert semantic(core) == before and core.commit_status(key) == Outcome.SUCCEEDED


@pytest.mark.parametrize("at", [math.nextafter(10, -math.inf), 10, 10.001])
def test_publication_expiry_precedes_next_open_and_external_outcome(at):
    clock, core = pending()
    commit = publish_event(core)
    result = core.inspect().results[0]
    clock.value = at
    transition = core.consider(commit)
    assert transition.id == ("T15" if at < 10 else "T90")
    state = core.inspect()
    assert state.results[0] is result
    if at >= 10:
        assert [x.id for x in state.transitions[-3:]] == ["T17", "T04", "T90"]
        assert state.observation.slot == 1 and state.observation.open
        assert state.receipts[0].outcome == Outcome.UNCONFIRMED
        assert core.consider(replace(commit, kind=Kind.CANCEL)).id == "T90"
        assert state.commits == 0


def test_final_clock_guard_cannot_reuse_an_earlier_preexpiry_sample():
    clock, core = pending()
    commit = publish_event(core)
    clock.value, clock.final = 9, True
    assert core.consider(commit).id == "T90"
    assert core.view().snapshot is None
    assert core.commit_status(commit.operation) == Outcome.UNCONFIRMED


@pytest.mark.parametrize(
    "field,value",
    [
        ("epoch", "f" * 32),
        ("slot", 1),
        ("ordinal", 2),
        ("kind", "EVALUATION"),
        ("slot", False),
        ("ordinal", True),
    ],
)
def test_stale_wrong_and_malformed_publication_keys_never_commit(field, value):
    _clock, core = pending()
    event = publish_event(core)
    before = semantic(core)
    assert (
        core.consider(replace(event, operation=replace(event.operation, **{field: value}))).id
        == "T90"
    )
    assert semantic(core) == before


@pytest.mark.parametrize(
    "bad",
    [
        Event(Kind.READINESS, EPOCH, value=1),
        Event(Kind.READINESS, EPOCH, value=False, source="unknown"),
        Event(Kind.READINESS, EPOCH, value=False, generation=2),
        Event(Kind.READINESS, "f" * 32, value=False),
    ],
)
def test_untrusted_readiness_cannot_mutate_state(bad):
    _clock, core = pending()
    before = semantic(core)
    assert core.consider(bad).id == "T90" and semantic(core) == before


def test_catchup_resolves_all_indices_and_retention_does_not_authorize_old_commit():
    clock, core = pending()
    key = publish_event(core).operation
    core.consider(publish_event(core))
    clock.value = 708
    core.advance()
    state = core.inspect()
    assert [r.slot for r in state.results] == list(range(7, 71))
    assert state.observation.slot == 70 and state.observation.misses == (70, 70, 70)
    assert state.observation.snapshot.slot == 0 and state.observation.snapshot_age_slots == 70
    assert core.commit_status(key) == Outcome.NOT_RETAINED
    assert state.commits == 1 and all(r.data_quality == "INCOMPLETE" for r in state.results)


def test_fractional_calendar_uses_identical_expiry_and_next_release_arithmetic():
    clock = Clock(0)
    core = CoordinatorCore(clock=clock, delta=0.1, window=0.08, epoch=EPOCH)
    core.consider(Event(Kind.INIT_OK, attempt=0))
    clock.value = 0.1
    core.advance()
    inputs(core)
    clock.value = 0.18 + 1e-10
    core.advance()
    evaluate(core)
    key = core.inspect().publication
    clock.value = 0.2
    core.consider(Event(Kind.PUB_OK, EPOCH, 0, key))
    assert [t.id for t in core.inspect().transitions[-3:]] == ["T17", "T04", "T90"]


@pytest.mark.parametrize(
    "values,condition",
    [
        ((19, 34.9, 69.9), "NORMAL"),
        ((20, 0, 40), "ALERT"),
        ((0, 35, 40), "ALERT"),
        ((0, 0, 70), "ALERT"),
    ],
)
def test_approved_policy_thresholds_and_input_order(values, condition):
    clock, core = initialized()
    inputs(core, values=values)
    clock.value = 8
    core.advance()
    assert evaluate(core).id == "T11"
    assert core.inspect().results[0].candidate.city_condition == condition


@pytest.mark.parametrize("kind", [Kind.OPEN, Kind.CUTOFF, Kind.EXPIRE])
def test_external_timer_replays_are_rejected_without_second_seal_or_slot(kind):
    _clock, core = initialized()
    before = semantic(core)
    assert core.consider(Event(kind, EPOCH, 0)).id == "T90"
    assert semantic(core) == before


def test_invalid_candidate_does_not_poison_a_valid_pending_evaluation():
    clock, core = initialized()
    inputs(core)
    clock.value = 8
    core.advance()
    before = semantic(core)
    assert evaluate(core, candidate=Candidate("wrong", "NORMAL", ())).id == "T90"
    assert semantic(core) == before
    assert evaluate(core).id == "T11"


def test_five_states_malformed_provenance_and_empty_trust_map():
    assert {s.value for s in State} == {
        "INITIALISING",
        "COLLECTING",
        "COMPUTING",
        "PUBLISHING",
        "DEGRADED",
    }
    clock = Clock(-10)
    core = CoordinatorCore(clock=clock, delta=10, window=8, epoch=EPOCH, readiness_sources={})
    core.consider(Event(Kind.INIT_OK, attempt=0))
    assert core.consider(Event(Kind.READINESS, EPOCH, value=False)).id == "T90"
    assert core.consider(Event(Kind.READINESS, EPOCH, value=False, source=[])).id == "T90"
    assert core.view().ready
    assert core.commit_status(OperationKey(EPOCH, [], "PUBLICATION")) == Outcome.NOT_RETAINED


def test_commit_request_cannot_replace_the_owner_held_candidate():
    _clock, core = pending()
    candidate = core.inspect().results[0].candidate
    commit = replace(publish_event(core), value=Candidate("forged", "ALERT", ()))
    assert core.consider(commit).id == "T15"
    assert core.view().snapshot.candidate is candidate


def test_multiple_sensor_misses_and_partial_return_do_not_authorize_recovery():
    clock, core = initialized()
    for slot, omitted, counts, state in [
        (0, ("air_quality", "noise"), (0, 1, 1), State.COLLECTING),
        (1, ("noise",), (0, 0, 2), State.DEGRADED),
        (2, ("traffic", "air_quality"), (1, 1, 0), State.DEGRADED),
    ]:
        clock.value = slot * 10
        core.advance()
        inputs(core, slot, omit=omitted)
        clock.value += 8
        core.advance()
        assert core.view().misses == counts and core.view().state == state
        assert core.view().snapshot is None


@pytest.mark.parametrize(
    "field,value", [("epoch", "f" * 32), ("slot", 2), ("kind", "PUBLICATION"), ("ordinal", 2)]
)
def test_wrong_evaluation_identity_and_context_preserve_pending_work(field, value):
    clock, core = initialized()
    inputs(core)
    clock.value = 8
    core.advance()
    state = core.inspect()
    event = Event(
        Kind.EVAL_OK,
        EPOCH,
        0,
        replace(state.evaluation, **{field: value}),
        value=demo_policy(tuple(x.value for x in state.frozen)),
        source="evaluation",
    )
    before = semantic(core)
    assert core.consider(event).id == "T90" and semantic(core) == before
    assert evaluate(core).id == "T11"
