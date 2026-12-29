"""Bounded network-thread buffers with one coalesced loop wakeup per client."""

import asyncio
import queue
import threading
from collections import Counter

from .messages import Control, DropCounts, RawEnvelope, Reason


class ThreadBridge:
    def __init__(
        self,
        data: asyncio.Queue[RawEnvelope],
        control: asyncio.Queue[Control],
        wake: asyncio.Event,
        *,
        capacity: int = 64,
        batch: int = 16,
    ):
        if min(data.maxsize, control.maxsize, capacity, batch) <= 0:
            raise ValueError("Bridge buffers and mailboxes must be bounded")
        self.loop = asyncio.get_running_loop()
        self.owner_thread = threading.get_ident()
        self.data, self.control, self.wake = data, control, wake
        self.failure: asyncio.Future[str] = self.loop.create_future()
        self._data: queue.Queue[RawEnvelope] = queue.Queue(maxsize=capacity)
        self._control: queue.Queue[Control] = queue.Queue(maxsize=8)
        self._lock = threading.Lock()
        self._drops: Counter[Reason] = Counter()
        self._pending = False
        self._closed = False
        self._fatal: str | None = None
        self.batch = batch

    def _schedule_locked(self):
        if not self._pending:
            self._pending = True
            try:
                self.loop.call_soon_threadsafe(self._drain)
            except RuntimeError:  # Closed loop: no successful transfer/observation is claimed.
                self._closed = True
                self._pending = False
                return False
        return True

    def offer(self, message: RawEnvelope):
        with self._lock:
            if self._closed:
                return False
            try:
                self._data.put_nowait(message)
            except queue.Full:
                self._drops[Reason.BRIDGE_OVERFLOW] += 1
            return self._schedule_locked()

    def control_event(self, message: Control):
        with self._lock:
            if self._closed:
                return False
            try:
                self._control.put_nowait(message)
            except queue.Full:
                self._fatal = "Critical bridge buffer exhausted"
            return self._schedule_locked()

    def drop(self, reason: Reason):
        with self._lock:
            if self._closed:
                return False
            self._drops[reason] += 1
            return self._schedule_locked()

    def fail(self, reason: str):
        with self._lock:
            if self._closed:
                return False
            self._fatal = reason
            return self._schedule_locked()

    @staticmethod
    def _take(buffer, limit):
        values = []
        for _ in range(limit):
            try:
                values.append(buffer.get_nowait())
                buffer.task_done()
            except queue.Empty:
                break
        return values

    def _fail_on_loop(self, reason):
        self.close()
        if not self.failure.done():
            self.failure.set_result(reason)
        self.wake.set()

    def _drain(self):
        assert threading.get_ident() == self.owner_thread
        with self._lock:
            if self._closed:
                return
            fatal = self._fatal
            controls = self._take(self._control, 8)
            data = self._take(self._data, self.batch)
            drops = self._drops
            self._drops = Counter()
        if fatal:
            self._fail_on_loop(fatal)
            return
        try:
            for message in controls:
                self.control.put_nowait(message)
            for message in data:
                try:
                    self.data.put_nowait(message)
                except asyncio.QueueFull:
                    drops[Reason.MAILBOX_OVERFLOW] += 1
            if drops:
                self.control.put_nowait(DropCounts(tuple(drops.items())))
        except (asyncio.QueueFull, asyncio.QueueShutDown):
            self._fail_on_loop("Reserved critical mailbox unavailable")
            return
        self.wake.set()
        with self._lock:
            if self._closed:
                return
            if not self._data.empty() or not self._control.empty() or self._drops or self._fatal:
                # Keep the flag while scheduling exactly one bounded continuation.
                self.loop.call_soon(self._drain)
            else:
                # Atomic empty/flag change: a later arrival schedules the next drain.
                self._pending = False

    def close(self):
        """Loop-owned stop; callbacks after this point are rejected, never queued."""
        assert threading.get_ident() == self.owner_thread
        with self._lock:
            self._closed = True
            self._pending = False
            discarded = len(self._take(self._data, self._data.maxsize))
            self._take(self._control, 8)
            return discarded

    @property
    def closed(self):
        with self._lock:
            return self._closed
