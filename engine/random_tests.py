
def chi_square_uniform(numbers, bins=10):
    n = len(numbers)
    observed = [0] * bins

    for number in numbers:
        if not 0 <= number < 1:
            raise ValueError("Els nombres han d'estar dins [0,1)")

        index = min(int(number * bins), bins - 1)
        observed[index] += 1

    expected = n / bins

    chi_square = sum(
        (obs - expected) ** 2 / expected
        for obs in observed
    )

    return {
        "observed": observed,
        "expected": expected,
        "chi_square": chi_square,
        "degrees_of_freedom": bins - 1
    }
