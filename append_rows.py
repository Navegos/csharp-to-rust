from pathlib import Path

rows = {
    "method.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "one public static method",
        "The class is a C# wrapper and is not emitted.",
        &[],
        &[accept(
            "public class Box { public static int Id(int value) { return value; } }",
        )],
    ),
    row(
        "expression-bodied methods",
        "The expression is checked against the return type and emitted like a return.",
        &[],
        &[accept(
            "public class Box { public static int Add(int a, int b) => a + b; }",
        )],
    ),
    row(
        "multiple methods",
        "A class must contain exactly one method.",
        &[],
        &[reject(
            "public class Box { public static int A(int value) { return value; } public static int B(int value) { return value; } }",
        )],
    ),
    row(
        "namespaces",
        "A namespace around the class is refused.",
        &[],
        &[reject(
            "namespace Example { public class Box { public static int Id(int value) { return value; } } }",
        )],
    ),
    row(
        "using directives",
        "A `using` directive is refused.",
        &[],
        &[reject(
            "using System; public class Box { public static int Id(int value) { return value; } }",
        )],
    ),
    row(
        "properties",
        "A property is refused.",
        &[],
        &[reject("public class Box { public int Value { get; set; } }")],
    ),
    row(
        "constructors",
        "A constructor is refused.",
        &[],
        &[reject("public class Box { public Box(int value) { } }")],
    ),
    row(
        "inheritance",
        "A base class list is refused.",
        &[],
        &[reject("public class Box : Base { public static int Id() { return 1; } }")],
    ),
    row(
        "async and await",
        "`async` methods and `await` expressions are refused.",
        &[],
        &[
            reject(
                "public class Box { public static async int Id(int value) { return value; } }",
            ),
            reject(
                "public class Box { public static int Id(int value) { await value; return value; } }",
            ),
        ],
    ),
    row(
        "multiple source files",
        "One source string must contain one class. A second class is refused.",
        &[],
        &[reject(
            "public class A { public static int Id() { return 1; } } public class B { public static int Id() { return 2; } }",
        )],
    ),
];
''',
    "attributes.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[row(
    "simple attributes",
    "A simple name is kept as metadata and is not emitted. Arguments and qualified names are refused.",
    &[],
    &[
        accept(
            "public class Box { [GpuKernel] public static int Id(int value) { return value; } }",
        ),
        reject(
            "public class Box { [GpuKernel(1)] public static int Id(int value) { return value; } }",
        ),
        reject(
            "public class Box { [System.Obsolete] public static int Id(int value) { return value; } }",
        ),
    ],
)];
''',
    "names.rs": '''
use super::{accept, row, Feature};

pub(crate) const ROWS: &[Feature] = &[row(
    "snake_case names",
    "A PascalCase method name is emitted in snake_case. C# names stay case-sensitive.",
    &[],
    &[accept(
        "public class Box { public static int WeightedSum(int value) { return value; } }",
    )],
)];
''',
    "types.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "primitive types",
        "`int`, `float`, `double`, and `bool`.",
        &[],
        &[
            accept("public class Box { public static int Id(int value) { return value + 1; } }"),
            accept(
                "public class Box { public static float Scale(float value) { return value + 2.0f; } }",
            ),
            accept(
                "public class Box { public static double Half(double value) { return value / 2.0; } }",
            ),
            accept("public class Box { public static bool Yes(bool value) { return true; } }"),
        ],
    ),
    row(
        "void methods",
        "A `void` return type is refused.",
        &[],
        &[reject(
            "public class Box { public static void Run() { return; } }",
        )],
    ),
    row(
        "implicit numeric conversions",
        "An `int` is not converted to `float` or `double` implicitly.",
        &[],
        &[reject(
            "public class Box { public static float Id(int value) { return value; } }",
        )],
    ),
    row(
        "arrays",
        "An array type such as `int[]` is refused.",
        &[],
        &[reject(
            "public class Box { public static int First(int[] value) { return 1; } }",
        )],
    ),
    row(
        "interfaces",
        "An interface declaration is refused.",
        &[],
        &[reject("public interface IBox { int Id(); }")],
    ),
    row(
        "generics",
        "A generic class is refused.",
        &[],
        &[reject(
            "public class Box<T> { public static int Id(int value) { return value; } }",
        )],
    ),
    row(
        "strings",
        "The `string` type is refused.",
        &[],
        &[reject(
            "public class Box { public static string Name(string value) { return value; } }",
        )],
    ),
    row(
        "collections",
        "A constructed collection type such as `List<int>` is refused.",
        &[],
        &[reject(
            "public class Box { public static int First(List<int> value) { return 1; } }",
        )],
    ),
];
''',
    "variables.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "locals",
        "A local has an explicit primitive type. The initializer is optional.",
        &[],
        &[accept(
            "public class Box { public static float Sum(float a, float weight) { float weighted = a * weight; return weighted; } }",
        )],
    ),
    row(
        "definite assignment",
        "A read is allowed only when every reachable path assigns the variable first.",
        &[],
        &[accept(
            "public class Box { public static int Pick(bool flag) { int count; if (flag) { count = 2; } else { count = 4; } return count; } }",
        )],
    ),
    row(
        "assignment",
        "Plain `=` to a parameter or local is supported. Compound assignment such as `+=` is refused.",
        &[],
        &[
            accept(
                "public class Box { public static int Set(int value) { value = value + 1; return value; } }",
            ),
            reject(
                "public class Box { public static int Set(int value) { value += 1; return value; } }",
            ),
        ],
    ),
    row(
        "increment and decrement",
        "Prefix and postfix `++` and `--` on a parameter or local.",
        &[],
        &[
            accept("public class Box { public static int Post(int value) { return value++; } }"),
            accept("public class Box { public static int Pre(int value) { return --value; } }"),
        ],
    ),
];
''',
    "control_flow.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "if / else / blocks",
        "Includes nested blocks and a return inside a branch.",
        &[],
        &[accept(
            "public class Box { public static int Sign(int value) { if (value < 0) { return -1; } else { return value; } } }",
        )],
    ),
    row(
        "loops",
        "`for`, `foreach`, `while`, and `do`.",
        &[
            "for_statement",
            "foreach_statement",
            "while_statement",
            "do_statement",
        ],
        &[
            reject(
                "public class Box { public static int Sum(int value) { for (int i = 0; i < value; i++) { return i; } return 0; } }",
            ),
            reject(
                "public class Box { public static int Sum(int value) { foreach (int i in value) { return i; } return 0; } }",
            ),
            reject(
                "public class Box { public static int Sum(int value) { while (value > 0) { return value; } return 0; } }",
            ),
            reject(
                "public class Box { public static int Sum(int value) { do { return value; } while (value > 0); } }",
            ),
        ],
    ),
    row(
        "switch statements",
        "A `switch` statement is refused.",
        &["switch_statement"],
        &[reject(
            "public class Box { public static int Id(int value) { switch (value) { default: return 1; } } }",
        )],
    ),
    row(
        "local functions",
        "A function declared inside a method is refused.",
        &["local_function_statement"],
        &[reject(
            "public class Box { public static int Id(int value) { int Nested(int x) { return x; } return Nested(value); } }",
        )],
    ),
    row(
        "exception handling",
        "`try` and `catch` are refused.",
        &[],
        &[reject(
            "public class Box { public static int Id(int value) { try { return value; } catch { return 0; } } }",
        )],
    ),
];
''',
    "operators.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "parentheses",
        "Parentheses in the C# source are kept in the Rust.",
        &[],
        &[accept(
            "public class Box { public static float Compute(float a, float b, float c) { return (a + b) * c; } }",
        )],
    ),
    row(
        "arithmetic and comparison operators",
        "`+`, `-`, `*`, `/`, `<`, `<=`, `>`, `>=`, `==`, and `!=`.",
        &[],
        &[accept(
            "public class Box { public static bool Check(int a, int b) { return a + 1 > b - 1 && a * 1 >= b / 1 && a < b && a <= b && a == b && a != b; } }",
        )],
    ),
    row(
        "boolean && and ||",
        "The right operand of `&&` and `||` is checked only on the path that evaluates it.",
        &[],
        &[accept(
            "public class Box { public static bool Check(bool a, bool b) { return a && b || a || b; } }",
        )],
    ),
    row(
        "unary ! and -",
        "Boolean negation and arithmetic negation.",
        &[],
        &[accept(
            "public class Box { public static int Check(int value, bool flag) { if (!flag) { return -value; } return value; } }",
        )],
    ),
    row(
        "method calls",
        "Calling a method is refused.",
        &["invocation_expression"],
        &[reject(
            "public class Box { public static int Call(int value) { return Abs(value); } }",
        )],
    ),
    row(
        "member access",
        "Reading or writing a member through `.` is refused.",
        &["member_access_expression"],
        &[reject(
            "public class Box { public static int Len(int value) { return value.Length; } }",
        )],
    ),
    row(
        "indexing",
        "An element access such as `value[0]` is refused.",
        &["element_access_expression"],
        &[reject(
            "public class Box { public static int First(int value) { return value[0]; } }",
        )],
    ),
    row(
        "casts",
        "A cast expression is refused.",
        &["cast_expression"],
        &[reject(
            "public class Box { public static int Id(float value) { return (int)value; } }",
        )],
    ),
    row(
        "conditional expressions",
        "The `? :` operator is refused.",
        &["conditional_expression"],
        &[reject(
            "public class Box { public static int Id(bool flag) { return flag ? 1 : 0; } }",
        )],
    ),
    row(
        "lambdas",
        "A lambda expression is refused.",
        &[],
        &[reject(
            "public class Box { public static int Id(int value) { return (x => x)(value); } }",
        )],
    ),
    row(
        "LINQ",
        "A query expression is refused.",
        &[],
        &[reject(
            "public class Box { public static int Id(int value) { return (from int x in value select x); } }",
        )],
    ),
];
''',
    "literals.rs": '''
use super::{accept, reject, row, Feature};

pub(crate) const ROWS: &[Feature] = &[
    row(
        "numeric and bool literals",
        "`true`, `false`, and real literals such as `2.0f`. An unsuffixed real is `double`.",
        &[],
        &[accept(
            "public class Box { public static bool Check() { return 2.0f > 1.0f && true && false == false; } }",
        )],
    ),
    row(
        "integer literals",
        "Decimal, hexadecimal, and binary literals, including digit separators and `int.MinValue`. Suffixes and values outside `int` are refused.",
        &[],
        &[
            accept(
                "public class Box { public static bool Check(int min, int max) { return 0x2A == 42 && 0b101010 == 42 && -2147483648 == min && 2147483647 == max; } }",
            ),
            reject("public class Box { public static bool Check() { return 1U == 1; } }"),
            reject("public class Box { public static bool Check() { return 2147483648 == 1; } }"),
        ],
    ),
];
''',
}

folder = Path("src/features")
for name, text in rows.items():
    path = folder / name
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8", newline="\n")
print("appended", len(rows))
