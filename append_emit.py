from pathlib import Path

extra = {
    "types.rs": '''
impl crate::PrimitiveType {
    pub(crate) fn rust(self) -> &'static str {
        match self {
            Self::I32 => "i32",
            Self::F32 => "f32",
            Self::F64 => "f64",
            Self::Bool => "bool",
        }
    }
}
''',
    "literals.rs": '''
use std::fmt::Write;

pub(crate) fn emit_integer(value: i32, out: &mut String) {
    write!(out, "{value}").unwrap();
}

pub(crate) fn emit_real(number: &str, ty: crate::PrimitiveType, out: &mut String) {
    if number.starts_with('.') {
        out.push('0');
    }
    write!(out, "{number}{}", ty.rust()).unwrap();
}

pub(crate) fn emit_bool(value: bool, out: &mut String) {
    write!(out, "{value}").unwrap();
}
''',
    "method.rs": '''
use std::fmt::Write;

use crate::ir::Method;

pub(crate) fn write_signature(method: &Method) -> String {
    let mut out = format!("pub fn {}(", method.rust_name);
    for (index, parameter) in method.parameters.iter().enumerate() {
        if index > 0 {
            out.push_str(", ");
        }
        let binding = if parameter.mutable { "mut " } else { "" };
        write!(
            out,
            "{binding}{}: {}",
            parameter.rust_name,
            parameter.primitive_type.rust()
        )
        .unwrap();
    }
    writeln!(out, ") -> {} {{", method.return_type.rust()).unwrap();
    out
}
''',
    "variables.rs": '''
use std::fmt::Write;

use crate::emit::{emit_expr, indent};
use crate::ir::UpdateOp;

pub(crate) fn emit_let(locals: &[crate::ir::Local], out: &mut String, depth: usize) {
    for local in locals {
        indent(out, depth);
        let binding = if local.mutable { "let mut" } else { "let" };
        write!(out, "{binding} {}: {}", local.name, local.ty.rust()).unwrap();
        if let Some(initializer) = &local.initializer {
            out.push_str(" = ");
            emit_expr(initializer, out);
        }
        out.push_str(";\\n");
    }
}

pub(crate) fn emit_expression_statement(expr: &Expr, out: &mut String) {
    let core = effect(expr);
    match &core.kind {
        ExprKind::Assign(target, value) => {
            emit_assignment(target, value, out);
            out.push(';');
        }
        ExprKind::Update(operator, target) => {
            emit_update_statement(*operator, target, core.ty, out);
            out.push(';');
        }
        _ => {
            emit_expr(expr, out);
            out.push(';');
        }
    }
}

pub(crate) fn emit_assign_value(target: &str, value: &Expr, out: &mut String) {
    out.push_str("{ ");
    emit_assignment(target, value, out);
    write!(out, "; {target} }}").unwrap();
}

fn emit_assignment(target: &str, value: &Expr, out: &mut String) {
    write!(out, "{target} = ").unwrap();
    emit_expr(value, out);
}

pub(crate) fn emit_update_value(operator: UpdateOp, target: &str, ty: crate::PrimitiveType, out: &mut String) {
    if operator.is_prefix() {
        out.push_str("{ ");
        emit_adjust(target, target, ty, operator.is_decrement(), out);
        write!(out, "; {target} }}").unwrap();
        return;
    }

    let previous = previous_binding(target);
    write!(out, "{{ let {previous} = {target}; ").unwrap();
    emit_adjust(target, &previous, ty, operator.is_decrement(), out);
    write!(out, "; {previous} }}").unwrap();
}

fn emit_update_statement(operator: UpdateOp, target: &str, ty: crate::PrimitiveType, out: &mut String) {
    emit_adjust(target, target, ty, operator.is_decrement(), out);
}

fn emit_adjust(target: &str, source: &str, ty: crate::PrimitiveType, decrement: bool, out: &mut String) {
    use crate::PrimitiveType::*;
    match ty {
        I32 => {
            let method = if decrement { "wrapping_sub" } else { "wrapping_add" };
            write!(out, "{target} = i32::{method}({source}, 1)").unwrap();
        }
        F32 | F64 => {
            let op = if decrement { "-" } else { "+" };
            let one = match ty {
                F32 => "1.0f32",
                F64 => "1.0f64",
                I32 | Bool => unreachable!("numeric update"),
            };
            write!(out, "{target} = {source} {op} {one}").unwrap();
        }
        Bool => unreachable!("bool has no increment"),
    }
}

/// A block-local name that is not the variable being updated.
fn previous_binding(target: &str) -> String {
    let mut name = String::from("previous");
    while name == target {
        name.push('_');
    }
    name
}

fn effect(expr: &Expr) -> &Expr {
    let mut current = expr;
    while let ExprKind::Group(inner) = &current.kind {
        current = inner;
    }
    current
}

impl UpdateOp {
    fn is_prefix(self) -> bool {
        matches!(self, Self::PreIncrement | Self::PreDecrement)
    }

    fn is_decrement(self) -> bool {
        matches!(self, Self::PreDecrement | Self::PostDecrement)
    }
}
''',
    "operators.rs": '''
use std::fmt::Write;

use crate::emit::emit_expr;
use crate::ir::BinaryOp;

pub(crate) fn emit_unary(operator: UnaryOp, operand: &Expr, ty: crate::PrimitiveType, out: &mut String) {
    if operator == UnaryOp::Negate && ty == crate::PrimitiveType::I32 {
        out.push_str("i32::wrapping_neg(");
        emit_argument(operand, out);
        out.push(')');
        return;
    }
    out.push(match operator {
        UnaryOp::Negate => '-',
        UnaryOp::Not => '!',
    });
    if matches!(operand.kind, ExprKind::Unary(..)) {
        emit_group(operand, out);
    } else {
        emit_expr(operand, out);
    }
}

pub(crate) fn emit_binary(
    operator: BinaryOp,
    left: &Expr,
    right: &Expr,
    ty: crate::PrimitiveType,
    out: &mut String,
) {
    use crate::ir::BinaryOp::*;

    let integer_method = match (ty, operator) {
        (crate::PrimitiveType::I32, Add) => "wrapping_add",
        (crate::PrimitiveType::I32, Subtract) => "wrapping_sub",
        (crate::PrimitiveType::I32, Multiply) => "wrapping_mul",
        (crate::PrimitiveType::I32, Divide) => "checked_div",
        _ => {
            emit_infix_operand(operator, left, out);
            write!(out, " {} ", operator.token()).unwrap();
            emit_infix_operand(operator, right, out);
            return;
        }
    };
    write!(out, "i32::{integer_method}(").unwrap();
    emit_argument(left, out);
    out.push_str(", ");
    emit_argument(right, out);
    out.push(')');
    if matches!(operator, Divide) {
        // C# runtime division can fail even when the divisor is a literal.
        out.push_str(".expect(\\"C# integer division by zero or overflow\\")");
    }
}

fn emit_argument(mut expr: &Expr, out: &mut String) {
    // The call delimits the argument, so its outer source parentheses are redundant.
    while let ExprKind::Group(inner) = &expr.kind {
        expr = inner;
    }
    emit_expr(expr, out);
}

fn emit_infix_operand(parent: BinaryOp, operand: &Expr, out: &mut String) {
    if parent.is_comparison() && matches!(operand.kind, ExprKind::Binary(child, ..) if child.is_comparison())
    {
        emit_group(operand, out);
    } else {
        emit_expr(operand, out);
    }
}

pub(crate) fn emit_group(expr: &Expr, out: &mut String) {
    out.push('(');
    emit_expr(expr, out);
    out.push(')');
}

impl BinaryOp {
    fn token(self) -> &'static str {
        match self {
            Self::Add => "+",
            Self::Subtract => "-",
            Self::Multiply => "*",
            Self::Divide => "/",
            Self::Less => "<",
            Self::LessEqual => "<=",
            Self::Greater => ">",
            Self::GreaterEqual => ">=",
            Self::Equal => "==",
            Self::NotEqual => "!=",
            Self::And => "&&",
            Self::Or => "||",
        }
    }

    fn is_comparison(self) -> bool {
        matches!(
            self,
            Self::Less
                | Self::LessEqual
                | Self::Greater
                | Self::GreaterEqual
                | Self::Equal
                | Self::NotEqual
        )
    }
}
''',
    "control_flow.rs": '''
use crate::emit::{emit_expr, emit_statement, emit_statements, indent};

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
    out.push_str("{\\n");
    match statement {
        Statement::Block(statements) => emit_statements(statements, out, depth + 1),
        statement => emit_statement(statement, out, depth + 1),
    }
    indent(out, depth);
    out.push('}');
}
''',
}

folder = Path("src/features")
for name, text in extra.items():
    path = folder / name
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8", newline="\n")
print("emit appended")
