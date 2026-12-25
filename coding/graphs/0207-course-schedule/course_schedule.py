"""Course Schedule: https://leetcode.com/problems/course-schedule/

A pair [a, b] means that b must be taken before a. V courses, E pairs.
"""
from collections import deque


def can_finish(num_courses, prerequisites):
    """DFS with three states. A course met again while in progress means a
    cycle. O(V + E) time and space.

    Recursive: a chain of about 500 courses hits Python's default recursion
    limit. Use can_finish_kahn there.
    """
    needs = [[] for _ in range(num_courses)]
    for course, prerequisite in prerequisites:
        needs[course].append(prerequisite)

    NEW, IN_PROGRESS, DONE = 0, 1, 2
    state = [NEW] * num_courses

    def dfs(course):
        if state[course] != NEW:
            return state[course] == DONE
        state[course] = IN_PROGRESS
        if not all(dfs(prerequisite) for prerequisite in needs[course]):
            return False
        state[course] = DONE
        return True

    return all(dfs(course) for course in range(num_courses))


def can_finish_kahn(num_courses, prerequisites):
    """Kahn's algorithm: keep taking courses with no open prerequisites.
    O(V + E) time and space."""
    unlocks = [[] for _ in range(num_courses)]
    open_needs = [0] * num_courses
    for course, prerequisite in prerequisites:
        unlocks[prerequisite].append(course)
        open_needs[course] += 1

    queue = deque(c for c in range(num_courses) if open_needs[c] == 0)
    taken = 0
    while queue:
        taken += 1
        for course in unlocks[queue.popleft()]:
            open_needs[course] -= 1
            if open_needs[course] == 0:
                queue.append(course)
    return taken == num_courses
