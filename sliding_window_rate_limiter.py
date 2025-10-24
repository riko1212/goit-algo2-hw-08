import time
from collections import deque


class SlidingWindowRateLimiter:
    def __init__(self, window_size=10, max_requests=1):
        self.window_size = window_size
        self.max_requests = max_requests
        self.user_messages = {}  # user_id -> deque of timestamps

    def _cleanup_window(self, user_id):
        now = time.time()
        if user_id not in self.user_messages:
            self.user_messages[user_id] = deque()
        window = self.user_messages[user_id]

        while window and now - window[0] > self.window_size:
            window.popleft()

    def can_send_message(self, user_id):
        self._cleanup_window(user_id)
        return len(self.user_messages[user_id]) < self.max_requests

    def record_message(self, user_id):
        self._cleanup_window(user_id)
        self.user_messages[user_id].append(time.time())

    def time_until_next_allowed(self, user_id):
        self._cleanup_window(user_id)
        if len(self.user_messages[user_id]) < self.max_requests:
            return 0
        now = time.time()
        return self.window_size - (now - self.user_messages[user_id][0])


if __name__ == "__main__":
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)
    user = "andriy"

    print("Відправляємо перше повідомлення:", limiter.can_send_message(user))
    limiter.record_message(user)

    print("Одразу ще одне:", limiter.can_send_message(user))
    print("Час до наступного дозволу:", f"{limiter.time_until_next_allowed(user):.2f} сек")

    time.sleep(10)
    print("Після 10 секунд:", limiter.can_send_message(user))