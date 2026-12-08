from pathlib import Path

root = Path("src")
check_path = root / "check.rs"
lines = check_path.read_text(encoding="utf-8").splitlines(keepends=True)


def chunk(start: int, end: int) -> str:
    text = "".join(lines[start - 1 : end])
    if text.startswith("fn "):
        text = "pub(crate) " + text
    text = text.replace("\nfn ", "\npub(crate) fn ")
    return text


def take(ranges: list[tuple[int, int]]) -> str:
    return "\n".join(chunk(start, end).rstrip() for start, end in ranges) + "\n"


modules = {
    "attributes": (
        """use tree_sitter::Node;

use crate::check::{concrete, location, node_text, significant_children};

""",
        [(400, 455)],
    ),
    "method": (
        """use std::collections::HashSet;

use tree_sitter::Node;

use crate::check::{
    check_expression, check_statements, concrete, location, node_text, only_significant_child,
    significant_children, Flow, Scope,
};
use crate::features::attributes::method_attributes;
use crate::features::names::rust_name;
use crate::features::types::{expect_type, map_type};
use crate::features::variables::apply_mutability;
use crate::ir::{Method, Parameter, Statement};
use crate::PrimitiveType;

""",
        [(224, 398), (457, 629)],
    ),
    "variables": (
        """use std::collections::HashSet;

use tree_sitter::Node;

use crate::check::{
    check_expression, concrete, location, node_text, only_significant_child, raw_children,
    significant_children, unknown_name, unsupported_expression, Checked, Flow, Scope,
};
use crate::features::types::{expect_type, map_type};
use crate::ir::{Expr, ExprKind, Local, Statement, UpdateOp};
use crate::PrimitiveType;

""",
        [(684, 815), (1173, 1264), (1285, 1349), (1358, 1382)],
    ),
    "control_flow": (
        """use std::collections::HashSet;

use tree_sitter::Node;

use crate::check::{
    check_expression, check_statement, concrete, join, location, node_text, Checked, Flow, Scope,
};
use crate::features::types::expect_type;
use crate::ir::{Expr, Statement};
use crate::PrimitiveType;

""",
        [(817, 872)],
    ),
    "operators": (
        """use std::collections::HashSet;

use tree_sitter::Node;

use crate::check::{
    check_expression, join, location, node_text, only_significant_child, Checked, Flow, Scope,
};
use crate::features::literals::{check_integer, checked_integer_constant};
use crate::features::variables::check_update;
use crate::ir::{BinaryOp, Expr, ExprKind, UnaryOp};
use crate::PrimitiveType;

""",
        [(931, 1171), (1393, 1408)],
    ),
    "types": (
        """use tree_sitter::Node;

use crate::check::{concrete, location, node_text};
use crate::PrimitiveType;

""",
        [(1410, 1447)],
    ),
    "literals": (
        """use tree_sitter::Node;

use crate::check::{location, node_text};
use crate::ir::{Expr, ExprKind};
use crate::PrimitiveType;

""",
        [(1384, 1391), (1449, 1503)],
    ),
    "names": (
        """const RUST_KEYWORDS: &[&str] = &[
    "abstract", "as", "async", "await", "become", "box", "break", "const", "continue", "crate",
    "do", "dyn", "else", "enum", "extern", "false", "final", "fn", "for", "gen", "if", "impl",
    "in", "let", "loop", "macro", "match", "mod", "move", "mut", "override", "priv", "pub", "ref",
    "return", "self", "Self", "static", "struct", "super", "trait", "true", "try", "type",
    "typeof", "unsafe", "unsized", "use", "virtual", "where", "while", "yield",
];

""",
        [(1505, 1547)],
    ),
}

feature_dir = root / "features"
feature_dir.mkdir(exist_ok=True)
for name, (header, ranges) in modules.items():
    (feature_dir / f"{name}.rs").write_text(header + take(ranges), encoding="utf-8", newline="\n")

drop = []
for _, ranges in modules.values():
    drop.extend(ranges)
drop.append((22, 28))
drop_lines = set()
for start, end in drop:
    drop_lines.update(range(start, end + 1))

kept = []
blank = 0
for index, line in enumerate(lines, start=1):
    if index in drop_lines:
        if blank < 1:
            kept.append("\n")
            blank += 1
        continue
    if line.strip() == "":
        blank += 1
        if blank > 2:
            continue
    else:
        blank = 0
    kept.append(line)

text = "".join(kept)
text = text.replace(
    "use tree_sitter::{Node, Parser};\n",
    """use tree_sitter::{Node, Parser};

use crate::features::control_flow::check_if;
use crate::features::literals::{check_integer, check_real};
use crate::features::method::{check_method, return_value, single_class, single_method};
use crate::features::operators::{check_binary, check_postfix, check_prefix};
use crate::features::types::expect_type;
use crate::features::variables::{check_assignment, check_local, is_side_effect, require_assigned};
""",
)
for name in [
    "check_statements",
    "check_statement",
    "check_expression",
    "join",
    "unknown_name",
    "unsupported_expression",
    "significant_children",
    "raw_children",
    "only_significant_child",
    "concrete",
    "location",
    "node_text",
]:
    text = text.replace(f"fn {name}(", f"pub(crate) fn {name}(")
text = text.replace("fn csharp(", "pub(crate) fn csharp(")
text = text.replace("fn is_numeric(", "pub(crate) fn is_numeric(")
text = text.replace("struct Binding<", "pub(crate) struct Binding<")
text = text.replace("struct Scope<", "pub(crate) struct Scope<")
text = text.replace("struct Flow<", "pub(crate) struct Flow<")
text = text.replace("struct Checked<", "pub(crate) struct Checked<")
for name in ["new", "lookup", "declare", "in_block", "with_parameters", "value", "after"]:
    text = text.replace(f"fn {name}(", f"pub(crate) fn {name}(")
text = text.replace("csharp_name: &'src str,", "pub(crate) csharp_name: &'src str,")
text = text.replace("rust_name: String,", "pub(crate) rust_name: String,")
text = text.replace("ty: PrimitiveType,", "pub(crate) ty: PrimitiveType,")
text = text.replace("reachable: bool,", "pub(crate) reachable: bool,")
text = text.replace("assigned: HashSet<&'src str>,", "pub(crate) assigned: HashSet<&'src str>,")
text = text.replace("maybe: HashSet<&'src str>,", "pub(crate) maybe: HashSet<&'src str>,")
text = text.replace("expr: Expr,", "pub(crate) expr: Expr,")
text = text.replace("when_true: Flow<'src>,", "pub(crate) when_true: Flow<'src>,")
text = text.replace("when_false: Flow<'src>,", "pub(crate) when_false: Flow<'src>,")
check_path.write_text(text, encoding="utf-8", newline="\n")
print("wrote", len(modules), "modules")
