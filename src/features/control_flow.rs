use std::collections::HashSet;

use tree_sitter::Node;

use crate::PrimitiveType;
use crate::check::{Flow, Scope, check_expression, check_statement, concrete, join, location};
use crate::emit::{emit_expr, emit_statement, emit_statements, indent};
use crate::features::types::expect_type;
use crate::ir::{Expr, Statement};

pub(crate) fn check_if<'src>(
    node: Node,
    source: &'src str,
    scope: &mut Scope<'src>,
    return_type: PrimitiveType,
    flow: &mut Flow<'src>,
    needs_mut: &mut HashSet<String>,
) -> Result<Statement, String> {
    let condition = node
        .child_by_field_name("condition")
        .ok_or_else(|| format!("if statement is missing a condition at {}", location(node)))?;
    let checked = check_expression(condition, source, scope, flow.clone(), needs_mut)?;
    expect_type(checked.expr.ty, PrimitiveType::Bool, condition)?;

    let consequence = node
        .child_by_field_name("consequence")
        .ok_or_else(|| format!("if statement is missing a body at {}", location(node)))?;
    let mut when_true = checked.when_true;
    let consequence = check_branch(
        consequence,
        source,
        scope,
        return_type,
        &mut when_true,
        needs_mut,
    )?;
    let alternative = node.child_by_field_name("alternative");
    let mut when_false = checked.when_false;
    let alternative = alternative
        .map(|node| check_branch(node, source, scope, return_type, &mut when_false, needs_mut))
        .transpose()?;
    *flow = join(&when_true, &when_false);
    Ok(Statement::If {
        condition: checked.expr,
        consequence: Box::new(consequence),
        alternative: alternative.map(Box::new),
    })
}

pub(crate) fn check_branch<'src>(
    node: Node,
    source: &'src str,
    scope: &mut Scope<'src>,
    return_type: PrimitiveType,
    flow: &mut Flow<'src>,
    needs_mut: &mut HashSet<String>,
) -> Result<Statement, String> {
    let node = concrete(node);
    if node.kind() == "local_declaration_statement" {
        return Err(format!(
            "a branch local declaration requires a block at {}",
            location(node)
        ));
    }
    check_statement(node, source, scope, return_type, flow, needs_mut)
}

pub(crate) fn emit_if(
    condition: &Expr,
    consequence: &Statement,
    alternative: Option<&Statement>,
    out: &mut String,
    depth: usize,
) {
    out.push_str("if ");
    emit_expr(condition, out);
    out.push(' ');
    emit_braced(consequence, out, depth);

    if let Some(alternative) = alternative {
        out.push_str(" else ");
        match alternative {
            Statement::If {
                condition,
                consequence,
                alternative,
            } => {
                emit_if(condition, consequence, alternative.as_deref(), out, depth);
            }
            branch => emit_braced(branch, out, depth),
        }
    }
}

pub(crate) fn emit_braced(statement: &Statement, out: &mut String, depth: usize) {
    out.push_str("{\n");
    match statement {
        Statement::Block(statements) => emit_statements(statements, out, depth + 1),
        statement => emit_statement(statement, out, depth + 1),
    }
    indent(out, depth);
    out.push('}');
}

use super::{Feature, accept, reject, row};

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
                "public class Box { public static int Sum(int value) { foreach (int i in new int[] { value }) { return i; } return 0; } }",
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
