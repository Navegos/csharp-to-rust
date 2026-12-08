#[test]
fn transpiles_add_example() {
    let source = include_str!("../../examples/add.cs");
    let generated = super::transpile(source).unwrap();
    assert_eq!(generated, super::ADD);
    super::assert_compiles("add", &generated);
}

#[test]
fn preserves_parentheses_around_addition() {
    let source = r#"
        public class Math
        {
            public static float Compute(float a, float b, float c)
            {
                return (a + b) * c;
            }
        }
    "#;
    let expected = "pub fn compute(a: f32, b: f32, c: f32) -> f32 {\n    (a + b) * c\n}\n";
    assert_eq!(super::transpile(source).unwrap(), expected);
}

#[test]
fn groups_comparisons_on_either_side_of_equality() {
    let generated = super::transpile(
        r#"
        public class Example {
            public static bool Check(int a, int b, bool flag) {
                return a < b == flag && flag != a >= b;
            }
        }
        "#,
    )
    .unwrap();
    super::assert_runs(
        "comparison_grouping",
        &generated,
        "assert!(check(1, 2, true)); assert!(check(2, 1, false)); assert!(!check(1, 2, false));",
    );
}

#[test]
fn wraps_runtime_int_arithmetic_with_rust_overflow_checks_on() {
    let generated = super::transpile(
        r#"
        public class Example {
            public static bool Wrap(int max, int min) {
                int sum = max + 1;
                int difference = min - 1;
                int product = max * 2;
                int negation = -min;
                return sum == min && difference == max && product == -2 && negation == min;
            }
        }
        "#,
    )
    .unwrap();
    super::assert_runs(
        "wrapping_arithmetic",
        &generated,
        "assert!(wrap(i32::MAX, i32::MIN));",
    );
}

#[test]
fn preserves_runtime_int_division_and_its_failure_cases() {
    let divide = super::transpile(
        "public class Example { public static int Divide(int x, int y) { return x / y; } }",
    )
    .unwrap();
    let divide_by_zero = super::transpile(
        "public class Example { public static int DivideByZero(int x) { return x / (2 - 2); } }",
    )
    .unwrap();
    super::assert_runs(
        "integer_division",
        &(divide + &divide_by_zero),
        r#"
        assert_eq!(divide(-7, 3), -2);
        assert!(std::panic::catch_unwind(|| divide(i32::MIN, -1)).is_err());
        assert!(std::panic::catch_unwind(|| divide_by_zero(1)).is_err());
        "#,
    );
}
