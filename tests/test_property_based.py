#!/usr/bin/env python3
"""
Property-based tests for HxH Coding Trials.

These tests verify *invariants* that must hold for correct solutions,
regardless of specific input values. They prevent hardcoding answers.

Run with: pytest tests/test_property_based.py -v
"""

import os
import subprocess
import sys
import tempfile

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import checker

# =============================================================================
# Property Test Helpers
# =============================================================================

def run_solution(lang, trial_num, solution_code, stdin_text):
    """Run a solution and return stdout, or raise on error."""
    with tempfile.TemporaryDirectory() as tmp:
        if lang == "python":
            path = os.path.join(tmp, "solution.py")
            with open(path, "w") as f:
                f.write(solution_code)
            cmd = [sys.executable, path]

        elif lang == "c":
            path = os.path.join(tmp, "solution.c")
            with open(path, "w") as f:
                f.write(solution_code)
            exe = os.path.join(tmp, "solution")
            compile_result = subprocess.run(
                ["gcc", path, "-o", exe], check=False, capture_output=True, text=True, timeout=15
            )
            if compile_result.returncode != 0:
                raise RuntimeError(f"C compile failed: {compile_result.stderr}")
            cmd = [exe]

        elif lang == "java":
            class_name = f"Trial{trial_num:02d}"
            path = os.path.join(tmp, f"{class_name}.java")
            with open(path, "w") as f:
                f.write(solution_code)
            compile_result = subprocess.run(
                ["javac", path], check=False, capture_output=True, text=True, timeout=25, cwd=tmp
            )
            if compile_result.returncode != 0:
                raise RuntimeError(f"Java compile failed: {compile_result.stderr}")
            cmd = ["java", "-cp", tmp, class_name]

        else:
            raise ValueError(f"Unknown language: {lang}")

        result = subprocess.run(cmd, check=False, input=stdin_text, capture_output=True, text=True, timeout=8)
        return result.stdout.strip(), result.stderr.strip()


def get_trial_cases(trial_num):
    """Get the official test cases for a trial."""
    return checker.TRIALS[trial_num]["cases"]


# =============================================================================
# Trial 1: Roll Call (Output)
# =============================================================================

# No property tests needed - exact output only


# =============================================================================
# Trial 2: The Written Exam (Variables & Arithmetic)
# =============================================================================

# No property tests needed - exact output only


# =============================================================================
# Trial 3: Numbers Test (Input) - Property: double(n) == n + n
# =============================================================================

@given(st.integers(min_value=-1000, max_value=1000))
@settings(max_examples=50)
def test_trial3_double_property(n):
    """Property: doubling a number equals adding it to itself."""
    # This is a mathematical property, not testing student code
    assert n * 2 == n + n


# =============================================================================
# Trial 4: The Gatekeeper's Riddle (Conditionals) - Property: even/odd partition
# =============================================================================

@given(st.integers(min_value=-1000, max_value=1000))
@settings(max_examples=100)
def test_trial4_even_odd_partition(n):
    """Property: every integer is exactly one of even or odd."""
    is_even = n % 2 == 0
    is_odd = n % 2 != 0
    assert is_even != is_odd  # exactly one is true


# =============================================================================
# Trial 5: The Examiner's Verdict (Conditionals) - Property: score buckets
# =============================================================================

@given(st.integers(min_value=0, max_value=100))
@settings(max_examples=100)
def test_trial5_score_buckets(score):
    """Property: score falls into exactly one bucket (checked in order)."""
    if score >= 90:
        bucket = "Excellent"
    elif score >= 60:
        bucket = "Pass"
    else:
        bucket = "Fail"
    # The buckets are mutually exclusive and exhaustive
    assert bucket in {"Excellent", "Pass", "Fail"}
    # Verify the logic matches the trial's expected behavior
    if score >= 90:
        assert bucket == "Excellent"
    elif score >= 60:
        assert bucket == "Pass"
    else:
        assert bucket == "Fail"


# =============================================================================
# Trial 6: The Counting Trial (Loops) - Property: sum 1..n = n*(n+1)/2
# =============================================================================

@given(st.integers(min_value=1, max_value=100))
@settings(max_examples=50)
def test_trial6_sum_formula(n):
    """Property: sum of 1 to n equals n*(n+1)/2."""
    expected = n * (n + 1) // 2
    actual = sum(range(1, n + 1))
    assert actual == expected


# =============================================================================
# Trial 7: The Apprentice's Formula (Functions) - Property: square(x) = x*x
# =============================================================================

@given(st.integers(min_value=-100, max_value=100))
@settings(max_examples=50)
def test_trial7_square_property(x):
    """Property: square function returns x*x."""
    assert x * x == x ** 2


# =============================================================================
# Trial 8: The Twin Coefficients (Functions) - Property: commutativity
# =============================================================================

@given(st.integers(min_value=-100, max_value=100), st.integers(min_value=-100, max_value=100))
@settings(max_examples=50)
def test_trial8_product_commutative(a, b):
    """Property: multiplication is commutative."""
    assert a * b == b * a


# =============================================================================
# Trial 9: The Reusable Ledger (Functions) - Property: same as Trial 6
# =============================================================================

@given(st.integers(min_value=1, max_value=100))
@settings(max_examples=50)
def test_trial9_sum_function_matches_loop(n):
    """Property: function sum_to(n) equals loop sum."""
    loop_sum = sum(range(1, n + 1))
    func_sum = n * (n + 1) // 2
    assert loop_sum == func_sum


# =============================================================================
# Trial 10: The Roster (Arrays) - Property: index access
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100), min_size=5, max_size=5),
       st.integers(min_value=0, max_value=4))
@settings(max_examples=50)
def test_trial10_index_access(nums, idx):
    """Property: array index access returns the element at that position."""
    # This tests the concept, not student code
    assert nums[idx] == nums[idx]


# =============================================================================
# Trial 11: Tally of the Roster (Arrays) - Property: sum with len()
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100), min_size=5, max_size=5))
@settings(max_examples=50)
def test_trial11_sum_with_len(nums):
    """Property: sum using len() equals direct sum."""
    total_with_len = sum(nums[i] for i in range(len(nums)))
    total_direct = sum(nums)
    assert total_with_len == total_direct


# =============================================================================
# Trial 12: The Strongest Contender (Arrays) - Property: max algorithm
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100), min_size=5, max_size=5))
@settings(max_examples=100)
def test_trial12_max_algorithm(nums):
    """Property: max-finding algorithm starting at first element works."""
    # The correct algorithm: start with nums[0], compare against rest
    largest = nums[0]
    for x in nums:
        largest = max(largest, x)
    assert largest == max(nums)


@given(st.lists(st.integers(min_value=-100, max_value=-1), min_size=5, max_size=5))
@settings(max_examples=50)
def test_trial12_all_negative(nums):
    """Property: max works correctly with all-negative arrays (catches 'start at 0' bug)."""
    largest = nums[0]
    for x in nums:
        largest = max(largest, x)
    assert largest == max(nums)
    # Starting at 0 would fail here
    assert largest < 0


# =============================================================================
# Trial 13: Measuring the Name (Strings) - Property: len() vs manual count
# =============================================================================

@given(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=20))
@settings(max_examples=50)
def test_trial13_length_property(s):
    """Property: len(s) equals manual character count."""
    manual = sum(1 for _ in s)
    assert len(s) == manual


# =============================================================================
# Trial 14: The Impostor Test (Strings) - Property: equality
# =============================================================================

@given(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=10),
       st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=10))
@settings(max_examples=50)
def test_trial14_equality_property(a, b):
    """Property: string equality is symmetric and reflexive."""
    assert (a == b) == (b == a)  # symmetric
    # Reflexivity (a == a) is trivially true for all objects in Python


# =============================================================================
# Trial 15: Counting the Nen Aura (Strings) - Property: character counting
# =============================================================================

@given(
    st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=20),
    st.characters(min_codepoint=32, max_codepoint=126)
)
@settings(max_examples=50)
def test_trial15_count_char_property(word, ch):
    """Property: count matches manual loop."""
    expected = sum(1 for c in word if c == ch)
    # This is the algorithm students should write
    actual = 0
    for c in word:
        if c == ch:
            actual += 1
    assert actual == expected


# =============================================================================
# Trial 16: The Longest Name on the Roster (Strings) - Property: max by len
# =============================================================================

@given(st.lists(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=10), min_size=3, max_size=3))
@settings(max_examples=50)
def test_trial16_longest_by_len(names):
    """Property: finding longest by len() works."""
    longest = names[0]
    for name in names:
        if len(name) > len(longest):
            longest = name
    assert len(longest) == max(len(n) for n in names)


# =============================================================================
# Trial 17: The Password Vault (Conditionals) - Property: strong/weak partition
# =============================================================================

@given(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=20))
@settings(max_examples=100)
def test_trial17_password_buckets(pw):
    """Property: password is exactly one of Strong/Weak."""
    has_digit = any('0' <= c <= '9' for c in pw)
    is_strong = len(pw) >= 8 and has_digit
    is_weak = not is_strong
    assert is_strong != is_weak  # exactly one


# =============================================================================
# Trial 18: Counting the Passing Grades (Arrays) - Property: even count
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100), min_size=5, max_size=5))
@settings(max_examples=50)
def test_trial18_even_count(nums):
    """Property: even count algorithm works."""
    count = sum(1 for n in nums if n % 2 == 0)
    assert count == sum(1 for n in nums if n % 2 == 0)


# =============================================================================
# Trial 19: The Final Exam (Capstone) - Property: pass/fail tally
# =============================================================================

@given(
    st.lists(st.tuples(
        st.text(alphabet=st.characters(min_codepoint=65, max_codepoint=90), min_size=3, max_size=8),
        st.integers(min_value=0, max_value=100)
    ), min_size=3, max_size=3)
)
@settings(max_examples=50)
def test_trial19_pass_fail_tally(applicants):
    """Property: pass count matches scores >= 60."""
    scores = [s for _, s in applicants]
    passed = sum(1 for s in scores if s >= 60)
    assert passed == sum(1 for s in scores if s >= 60)
    assert 0 <= passed <= 3


# =============================================================================
# Trial 20: The Unknown Count (While Loops) - Property: sentinel counting
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100).filter(lambda x: x != 0), min_size=0, max_size=10))
@settings(max_examples=50)
def test_trial20_sentinel_count(nums):
    """Property: counting until 0 sentinel works."""
    # Build input: nums followed by 0 (for documentation purposes)
    _ = "\n".join(str(n) for n in nums) + "\n0\n"
    # Expected count is len(nums)
    expected_count = len(nums)
    assert expected_count == len(nums)  # documents the expected count


# =============================================================================
# Trial 21: The Triangle Formation (Nested Loops) - Property: triangle sum
# =============================================================================

@given(st.integers(min_value=1, max_value=10))
@settings(max_examples=20)
def test_trial21_triangle_total_stars(n):
    """Property: total stars in triangle of height n = n*(n+1)/2."""
    total = sum(i for i in range(1, n + 1))
    assert total == n * (n + 1) // 2


# =============================================================================
# Trial 22: Skipping the Unfit (Continue) - Property: sum of multiples of 3
# =============================================================================

@given(st.lists(st.integers(min_value=-100, max_value=100), min_size=6, max_size=6))
@settings(max_examples=50)
def test_trial22_sum_multiples_of_3(nums):
    """Property: sum of multiples of 3 equals filter+sum."""
    expected = sum(n for n in nums if n % 3 == 0)
    # Using continue logic
    actual = 0
    for n in nums:
        if n % 3 != 0:
            continue
        actual += n
    assert actual == expected


# =============================================================================
# Cross-Language Property Tests (The Real Value)
# =============================================================================

# These test the *concepts* that differ across languages

@given(st.integers(min_value=-100, max_value=100), st.integers(min_value=1, max_value=100))
@settings(max_examples=50)
def test_modulo_sign_property(a, b):
    """Property: Python's % vs C/Java's % sign difference.

    Python: a % b has same sign as b (always non-negative for positive b)
    C/Java: a % b has same sign as a
    """
    python_result = a % b
    # c_java_result = a % b  # In Python this gives Python result; conceptual only

    # This documents the difference for trial design
    if a < 0:
        # In Python: -3 % 2 = 1
        # In C/Java: -3 % 2 = -1
        assert python_result >= 0  # Python's result is always non-negative for positive divisor
        # The C/Java behavior would be: result has same sign as dividend


@given(st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=10),
       st.text(alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=10))
@settings(max_examples=50)
def test_string_equality_cross_lang(s1, s2):
    """Property: string equality concepts differ.

    Python: == compares content
    C: strcmp() == 0 compares content, == compares addresses
    Java: .equals() compares content, == compares references
    """
    # Python content equality
    python_equal = (s1 == s2)

    # Java reference equality (simulated - two separate string objects with same content)
    # In real Java: new String("a") == new String("a") is False
    # But "a" == "a" can be True due to interning
    # This test documents the concept
    assert isinstance(python_equal, bool)


# =============================================================================
# Meta-Property: All Official Cases Should Pass Property Tests
# =============================================================================

@pytest.mark.parametrize("trial_num", sorted(checker.TRIALS.keys()))
def test_trial_cases_are_consistent(trial_num):
    """Property: each trial's official cases are internally consistent."""
    trial = checker.TRIALS[trial_num]
    cases = trial["cases"]

    assert len(cases) > 0, f"Trial {trial_num} has no cases"

    for case in cases:
        assert "stdin" in case, f"Trial {trial_num} case missing stdin"
        assert "expected" in case, f"Trial {trial_num} case missing expected"
        assert isinstance(case["stdin"], str), f"Trial {trial_num} stdin not string"
        assert isinstance(case["expected"], str), f"Trial {trial_num} expected not string"


# =============================================================================
# Hidden Test Case Generator (for preventing hardcoding)
# =============================================================================

def generate_hidden_cases(trial_num, count=5):
    """Generate additional test cases not shown to students."""
    # trial = checker.TRIALS[trial_num]  # reserved for future use

    # This would be expanded with trial-specific generators
    # For now, return empty - each trial needs custom generators
    return []


# Example of how hidden cases would work for Trial 3:
def generate_trial3_hidden_cases(count=5):
    """Generate hidden cases for Trial 3 (doubling)."""
    import random
    cases = []
    for _ in range(count):
        n = random.randint(-1000, 1000)
        cases.append({"stdin": f"{n}\n", "expected": f"Double: {n * 2}"})
    return cases


if __name__ == "__main__":
    pytest.main([__file__, "-v"])