# Arrays and strings

Python facts, choice of data structure, common patterns with code, and typical traps.

- [Python facts](#python-facts)
- [Choosing a data structure](#choosing-a-data-structure)
- [From constraints to complexity](#from-constraints-to-complexity)
- [From wording to pattern](#from-wording-to-pattern)
- [Patterns](#patterns)
  - [Sliding window](#sliding-window)
  - [Binary search on the answer](#binary-search-on-the-answer)
  - [Rotated sorted list](#rotated-sorted-list)
  - [Read and write pointers](#read-and-write-pointers)
  - [Monotonic deque](#monotonic-deque)
  - [Matrix](#matrix)
  - [Strings](#strings)
- [Common traps](#common-traps)

## Python facts

### Sequence types

An array is one contiguous block of memory. The address of element `i` is `base + i * element_size`, so access by index is O(1). Inserting in the middle is O(n), because everything after the gap must move.

| Type | What it stores | Mutable | Hashable |
|---|---|---|---|
| `list` | Contiguous references to objects, not the objects themselves | yes | no |
| `tuple` | Same layout as a list, fixed after creation | no | only if all its elements are |
| `str` | Unicode code points | no | yes |
| `array.array` | Raw numbers, less memory than a list | yes | no |
| `bytes`, `bytearray` | Raw bytes | no, yes | yes, no |
| `set`, `dict` | Hash table | yes | no |
| `frozenset` | Hash table | no | yes |

Only hashable objects can be dictionary keys or set elements.

### Cost of common operations

| Operation | Time | Note |
|---|---|---|
| `a[i]`, `len(a)` | O(1) | |
| `a.append(x)` | O(1) amortized | |
| `a.pop()` | O(1) | |
| `a.pop(0)`, `a.insert(0, x)` | O(n) | shifts all elements |
| `x in a`, `a.index(x)`, `a.count(x)`, `a.remove(x)` | O(n) | linear scan |
| `a[i:j]` | O(j - i) | always a copy |
| `a + b` | O(n + m) | new object |
| `a.sort()`, `sorted(a)` | O(n log n) | Timsort, stable |
| `a.reverse()`, `a[::-1]` | O(n) | in place, or a new list |
| `"".join(parts)` | O(total length) | |
| `x in some_set`, `d[key]` | O(1) average | O(n) in the worst case |
| `bisect_left(a, x)` | O(log n) | `a` must be sorted |
| `insort(a, x)` | O(n) | fast search, slow insert |

**Why append is O(1) amortized.** A list reserves more space than it needs. When the space is full, it allocates a larger block and copies everything, which is O(n). The new size grows in proportion to the old one, so this happens rarely. Over n appends the total cost is O(n).

### Copies

| Code | Result |
|---|---|
| `b = a` | No copy. Both names refer to the same object. |
| `b = a[:]`, `a.copy()`, `list(a)` | Shallow copy: new outer list, same inner objects. |
| `b = copy.deepcopy(a)` | Copies all nested objects. |

A shallow copy is enough for a flat list of numbers or strings. For a matrix, copy each row:

```python
matrix = [[1, 2], [3, 4]]
copied = [row[:] for row in matrix]
copied[0][0] = 9
assert matrix[0][0] == 1
```

Multiplying a list of lists repeats the same inner list:

```python
wrong = [[0] * 3] * 2
wrong[0][0] = 1
assert wrong == [[1, 0, 0], [1, 0, 0]]  # both rows changed

right = [[0] * 3 for _ in range(2)]
right[0][0] = 1
assert right == [[1, 0, 0], [0, 0, 0]]
```

### Building strings

Strings are immutable. `result += piece` can copy the whole string each time, so a loop can cost O(n²). CPython sometimes avoids the copy, but the language does not guarantee it. Collect the parts and join them once:

```python
def repeat_each(s):
    parts = []
    for ch in s:
        parts.append(ch * 2)
    return "".join(parts)  # O(n) in total

assert repeat_each("abc") == "aabbcc"
```

To change single characters, convert to a list, edit it, and join it again.

### Useful tools

```python
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate

# count of a value in a sorted list, O(log n)
nums = [1, 3, 3, 3, 8]
assert bisect_right(nums, 3) - bisect_left(nums, 3) == 3

# frequencies; subtraction keeps only positive counts
assert Counter("banana")["a"] == 3
assert Counter("aab") - Counter("abb") == Counter("a")

# grouping without a check for missing keys
by_length = defaultdict(list)
for word in ["to", "be", "or", "not"]:
    by_length[len(word)].append(word)
assert by_length[3] == ["not"]

# running sums
assert list(accumulate([1, 2, 3])) == [1, 3, 6]

# sort by several keys: longer first, then alphabetical
assert sorted(["b", "aa", "a"], key=lambda w: (-len(w), w)) == ["aa", "a", "b"]

# letter to index and back
assert ord("c") - ord("a") == 2 and chr(ord("a") + 2) == "c"

# parallel iteration stops at the shorter input
assert list(zip([1, 2, 3], "ab")) == [(1, "a"), (2, "b")]

# unpacking
first, *rest = [1, 2, 3]
assert (first, rest) == (1, [2, 3])
```

## Choosing a data structure

| Need | Structure | Cost | Avoid it when |
|---|---|---|---|
| Ordered, indexed, changeable sequence | `list` | index and append O(1) | elements are often removed from the front |
| Fixed record, dictionary key, grid position | `tuple` | index O(1) | elements must change |
| "Have I seen this?", unique values | `set` | O(1) average | order or extra data per element matters |
| Counts, index of a value, groups, cache | `dict`, `Counter` | O(1) average | keys are small dense integers: a list is simpler |
| Queue, add and remove at both ends | `collections.deque` | both ends O(1) | access in the middle is needed: O(n) |
| Repeated minimum or maximum, top k | `heapq` | push and pop O(log n), look at the minimum O(1) | the full sorted order is needed once: sort |
| Large list of plain numbers | `array.array` | like a list, less memory | types are mixed |

Details that often matter:

- A `dict` keeps insertion order since Python 3.7. A `set` has no guaranteed order.
- `heapq` is a min-heap. For a maximum, push negated values.
- `heapq.heapify` builds a heap in O(n), not O(n log n).
- For lowercase letters, `[0] * 26` is a fast counter. Turn it into a tuple to use it as a key.

## From constraints to complexity

The limit on n shows which running time is expected. The table assumes about 10⁸ simple steps per second in a compiled language. Plain Python loops are often 10 to 100 times slower.

| Limit on n | Acceptable time | Typical techniques |
|---|---|---|
| up to about 10 | O(n!) | permutations |
| up to about 20 | O(2ⁿ) | subsets, backtracking, bitmask DP |
| up to about 500 | O(n³) | DP over ranges |
| up to about 5,000 | O(n²) | DP over pairs, nested loops |
| up to about 10⁶ | O(n log n) or O(n) | sorting, heap, sliding window, two pointers, hash map |
| 10⁸ and more | O(n) with small constants, or O(log n) | formulas, binary search |

Other limits carry information too:

- **Small value range:** a counting array can replace a hash map.
- **Large value range:** no array indexed by value. Use hashing or sorting.
- **Only non-negative numbers:** window sums grow when the window grows, so a sliding window works.
- **Lowercase letters only:** counters need O(1) space.

## From wording to pattern

See the table at the top of [Coding patterns](patterns.md).

**Subarray, substring, subsequence.** Subarrays and substrings are contiguous. There are n(n + 1) / 2 non-empty ones. A subsequence keeps the order but may skip elements. There are 2ⁿ of them, with the empty one. Windows and prefix sums work only for contiguous parts.

## Patterns

These are in [Coding patterns](patterns.md), with code:

- [Pair with a given sum](patterns.md#two-pointers)
- [Longest part with at most k distinct characters](patterns.md#sliding-window)
- [Range sums and subarrays with sum k](patterns.md#prefix-sums-and-difference-arrays)
- [Many range updates](patterns.md#prefix-sums-and-difference-arrays)
- [Group by a shared key](patterns.md#hashing-and-counting)
- [Merge intervals, most overlapping intervals](patterns.md#intervals)
- [First position with a value of at least x](patterns.md#binary-search)
- [Days until a warmer one](patterns.md#monotonic-stack)
- [Largest sum of a contiguous part (Kadane)](patterns.md#dynamic-programming)

### Sliding window

Keep a window and update its state when one element enters or leaves. It works when a valid window stays valid after it shrinks, or when the size is fixed.

Fixed size, largest sum of k neighbors:

```python
def max_window_sum(nums, k):  # needs 1 <= k <= len(nums)
    window = best = sum(nums[:k])
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best

assert max_window_sum([2, 1, 5, 1, 3], 2) == 6
```

O(n) time. A window of variable size is in [Coding patterns](patterns.md#sliding-window).

### Binary search on the answer

To minimize a value, test whether a given value is enough. If a larger value is always enough too, search for the smallest one. Example: split a list into at most k contiguous parts so that the largest part sum is as small as possible.

```python
def smallest_largest_sum(nums, k):
    def parts_needed(limit):
        parts, current = 1, 0
        for num in nums:
            if current + num > limit:
                parts += 1
                current = 0
            current += num
        return parts

    low, high = max(nums), sum(nums)
    while low < high:
        mid = (low + high) // 2
        if parts_needed(mid) <= k:
            high = mid
        else:
            low = mid + 1
    return low

assert smallest_largest_sum([4, 2, 7, 3, 5], 2) == 13
```

This needs non-negative numbers. The time is O(n log S), where S is the sum of the list.

See [Split Array Largest Sum](../binary-search/0410-split-array-largest-sum/README.md).

### Rotated sorted list

At least one half around the middle is still sorted. Check whether the target lies in it.

```python
def search_rotated(nums, target):  # distinct values
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[low] <= nums[mid]:  # left half is sorted
            if nums[low] <= target < nums[mid]:
                high = mid - 1
            else:
                low = mid + 1
        else:                       # right half is sorted
            if nums[mid] < target <= nums[high]:
                low = mid + 1
            else:
                high = mid - 1
    return -1

assert search_rotated([6, 8, 9, 1, 3], 1) == 3
assert search_rotated([6, 8, 9, 1, 3], 7) == -1
```

### Read and write pointers

To filter a list in place, one pointer reads and one marks where the next kept element goes.

```python
def move_zeros_to_end(nums):
    write = 0
    for read in range(len(nums)):
        if nums[read] != 0:
            nums[write], nums[read] = nums[read], nums[write]
            write += 1

values = [0, 4, 0, 7]
move_zeros_to_end(values)
assert values == [4, 7, 0, 0]
```

O(n) time and O(1) space. See [Remove Duplicates from Sorted Array](../two-pointers/0026-remove-duplicates-sorted/README.md).

### Monotonic deque

The idea of the [monotonic stack](patterns.md#monotonic-stack), with a deque, gives the maximum of every window. The front holds the maximum. Smaller values at the back can never become the maximum, so they are removed.

```python
from collections import deque

def window_maximums(nums, k):
    result = []
    candidates = deque()  # positions, their values decrease
    for i, num in enumerate(nums):
        while candidates and nums[candidates[-1]] <= num:
            candidates.pop()
        candidates.append(i)
        if candidates[0] <= i - k:  # left the window
            candidates.popleft()
        if i >= k - 1:
            result.append(nums[candidates[0]])
    return result

assert window_maximums([4, 2, 1, 5, 3], 3) == [4, 5, 5]
```

### Matrix

- **Flat index:** `index = row * cols + col`, and back with `row, col = divmod(index, cols)`.
- **Rotate by 90 degrees clockwise:** swap rows with columns, then reverse each row.
- **Spiral order:** keep four borders and move one inward after each side.
- **Regions:** start a BFS or DFS at each unvisited cell. The time is O(rows × cols). See [Number of Islands](../graphs/0200-number-of-islands/README.md).

```python
def rotate_clockwise(matrix):  # square, in place
    n = len(matrix)
    for i in range(n):
        for j in range(i + 1, n):
            matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
    for row in matrix:
        row.reverse()

grid = [[1, 2], [3, 4]]
rotate_clockwise(grid)
assert grid == [[3, 1], [4, 2]]
```

### Strings

- **Palindromes inside a string:** expand around each center, O(n²) time and O(1) space. See [Longest Palindromic Substring](../two-pointers/0005-longest-palindromic-substring/README.md).
- **Anagrams:** compare counts, not sets. See [Valid Anagram](../arrays-and-hashing/0242-valid-anagram/README.md).
- **Numbers inside text:** build them digit by digit.

```python
def sum_of_numbers(text):
    total = current = 0
    for ch in text:
        if "0" <= ch <= "9":
            current = current * 10 + int(ch)
        else:
            total += current
            current = 0
    return total + current  # the text may end with a number

assert sum_of_numbers("12 cats, 3 dogs, 40") == 55
```

## Common traps

| Trap | What happens | Better |
|---|---|---|
| `a.pop(0)` in a loop | O(n) each time | `deque.popleft()` |
| `x in a_list` in a loop | O(n²) in total | build a set first |
| `s += piece` in a loop | can be O(n²) | `"".join(parts)` |
| Slices in recursion | each call copies | pass start and end positions |
| `a = a.sort()` | `a` becomes `None` | `a.sort()` or `a = sorted(a)` |
| `b = a` | changes in `b` show up in `a` | `b = a[:]` |
| `[[0] * n] * m` | all rows are the same list | `[[0] * n for _ in range(m)]` |
| List as a dictionary key | `TypeError` | tuple or string |
| Removing elements while looping over the list | elements are skipped | build a new list |
| Changing the size of a set or dictionary while looping over it | `RuntimeError` | loop over `list(...)` |
| `s[-1]` after a pointer went below 0 | reads the last character, no error | check the bounds first |
| `best = 0` for a maximum sum | wrong for negative numbers | start with the first element |

Removing while looping, as an example:

```python
nums = [2, 2, 3]
for num in nums:
    if num == 2:
        nums.remove(num)
assert nums == [2, 3]  # one 2 was skipped

nums = [2, 2, 3]
nums = [num for num in nums if num != 2]
assert nums == [3]
```

**Borders.** `a[i:j]` does not include `j`. With `while low <= high`, both ends are part of the search range, so use `mid + 1` and `mid - 1`. With `while low < high` and `high = mid`, the right end is a possible answer. Mixing the two styles gives endless loops or missed elements.

**Special inputs.** Empty input, one element, all elements equal, only negative numbers, a target that is absent.

**Duplicates.** Problems that ask for unique combinations need a rule to skip equal neighbors after sorting.

**Negative numbers and `%`.** In Python, `-7 % 3` is 2 and `-7 // 3` is -3. In C++ and Java, `-7 % 3` is -1 and `-7 / 3` is -2.

**Unicode.** `len(s)` counts code points, not bytes and not visible characters. The letter é can be one code point or two. Normalize the text before comparing.
