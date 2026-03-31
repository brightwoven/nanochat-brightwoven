"""
HTTP-based conversation queue client for collaborative training.

Provides a Queue-like interface that fetches conversations from the exploration server
via HTTP endpoints. This allows the training script (running in a separate process)
to access the conversation queue.
"""

from __future__ import annotations

import time
import requests
from queue import Empty
from typing import Optional, Dict, Any
from nanochat.training_auth import get_or_create_training_secret


class HTTPConversationQueue:
    """
    Queue-like interface that fetches conversations from HTTP endpoints.
    
    This class provides the same interface as queue.Queue, allowing it to be
    used as a drop-in replacement in the conversation data loader.
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:8001",
        timeout: int = 60,
        retry_delay: float = 1.0,
        max_retries: int = 3
    ):
        """
        Initialize HTTP conversation queue client.
        
        Args:
            base_url: Base URL of exploration server
            timeout: Timeout for queue.get() operations (seconds)
            retry_delay: Delay between retries on connection errors (seconds)
            max_retries: Maximum number of retries on connection errors
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.retry_delay = retry_delay
        self.max_retries = max_retries
        self.session = requests.Session()
        
        # Get training secret for authentication
        self.secret = get_or_create_training_secret()
        self.session.headers.update({
            'X-Training-Secret': self.secret
        })
        
        # Verify connection on init
        self._verify_connection()
    
    def _verify_connection(self):
        """Verify that the server is reachable."""
        try:
            response = self.session.get(
                f"{self.base_url}/exploration/training/queue/status",
                timeout=5
            )
            if response.status_code == 200:
                print(f"[HTTPConversationQueue] ✅ Connected to exploration server at {self.base_url}")
            else:
                print(f"[HTTPConversationQueue] ⚠️  Server returned status {response.status_code}")
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Could not connect to exploration server at {self.base_url}. "
                f"Make sure the server is running."
            )
        except Exception as e:
            print(f"[HTTPConversationQueue] ⚠️  Warning: Could not verify connection: {e}")
    
    def get(self, timeout: Optional[int] = None) -> Dict[str, Any]:
        """
        Get next conversation from queue (blocking with polling).
        
        Args:
            timeout: Timeout in seconds (uses self.timeout if None)
            
        Returns:
            Conversation dictionary with 'messages' list
            
        Raises:
            Empty: If queue is empty and timeout expires
            ConnectionError: If server is unreachable
        """
        timeout = timeout if timeout is not None else self.timeout
        start_time = time.time()
        poll_interval = 2.0  # Poll every 2 seconds
        
        # Poll until we get a conversation or timeout
        while True:
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                raise Empty(f"Queue get() timed out after {timeout}s")
            
            # Retry logic for connection errors
            for attempt in range(self.max_retries):
                try:
                    response = self.session.get(
                        f"{self.base_url}/exploration/training/queue/get-next",
                        timeout=5  # Short timeout for each request
                    )
                    
                    if response.status_code == 204:
                        # Queue is empty - wait and poll again
                        remaining_time = timeout - elapsed
                        if remaining_time <= 0:
                            raise Empty(f"Queue is empty and timeout expired")
                        
                        sleep_time = min(poll_interval, remaining_time)
                        time.sleep(sleep_time)
                        break  # Break out of retry loop, continue polling
                        
                    elif response.status_code == 200:
                        return response.json()
                    elif response.status_code == 401:
                        raise PermissionError("Invalid training secret. Check authentication.")
                    else:
                        raise RuntimeError(
                            f"Server returned status {response.status_code}: {response.text}"
                        )
                        
                except requests.exceptions.ConnectionError as e:
                    if attempt < self.max_retries - 1:
                        print(f"[HTTPConversationQueue] ⚠️  Connection error (attempt {attempt + 1}/{self.max_retries}), retrying in {self.retry_delay}s...")
                        time.sleep(self.retry_delay)
                        continue
                    else:
                        raise ConnectionError(
                            f"Could not connect to exploration server after {self.max_retries} attempts: {e}"
                        )
                except requests.exceptions.Timeout:
                    # Request timeout - continue polling
                    break
                except Empty:
                    raise  # Re-raise Empty exceptions
                except Exception as e:
                    if "Empty" in str(e) or "timeout" in str(e).lower():
                        raise  # Re-raise timeout/empty exceptions
                    raise RuntimeError(f"Unexpected error getting conversation: {e}")
            
            # If we got here, we're continuing to poll (queue was empty)
            # The loop will continue
    
    def qsize(self) -> int:
        """
        Get current queue size.
        
        Returns:
            Number of conversations in queue
        """
        try:
            response = self.session.get(
                f"{self.base_url}/exploration/training/queue/status",
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("current_size", 0)
            else:
                return 0
        except Exception as e:
            print(f"[HTTPConversationQueue] ⚠️  Warning: Could not get queue size: {e}")
            return 0
    
    def empty(self) -> bool:
        """
        Check if queue is empty.
        
        Returns:
            True if queue is empty, False otherwise
        """
        return self.qsize() == 0
    
    def mark_processed(self, count: int = 1):
        """
        Mark conversations as processed (called after a batch is successfully created).
        
        Args:
            count: Number of conversations to mark as processed (default: 1)
        """
        try:
            response = self.session.post(
                f"{self.base_url}/exploration/training/queue/mark-processed",
                json={"count": count},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                pending = data.get("pending_count", 0)
                if pending > 0:
                    print(f"[HTTPConversationQueue] ✅ Marked {count} conversation(s) as processed ({pending} still pending)")
            else:
                print(f"[HTTPConversationQueue] ⚠️  Warning: mark_processed returned status {response.status_code}")
        except Exception as e:
            print(f"[HTTPConversationQueue] ⚠️  Warning: Could not mark conversations as processed: {e}")
    
    def restore_pending(self):
        """
        Restore pending conversations back to the queue.
        Call this if training stops before a batch completes.
        """
        try:
            response = self.session.post(
                f"{self.base_url}/exploration/training/queue/restore-pending",
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                restored = data.get("restored_count", 0)
                if restored > 0:
                    print(f"[HTTPConversationQueue] ✅ Restored {restored} pending conversation(s) to queue")
                return restored
            else:
                print(f"[HTTPConversationQueue] ⚠️  Warning: restore_pending returned status {response.status_code}")
                return 0
        except Exception as e:
            print(f"[HTTPConversationQueue] ⚠️  Warning: Could not restore pending conversations: {e}")
            return 0

