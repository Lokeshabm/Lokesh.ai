"""
Propositional Logic Processor for Lokesh.ai

This module provides propositional logic capabilities including:
- Parsing propositional logic expressions
- Truth table generation
- Logical equivalence checking
- Normal form conversion
- Logical inference
"""

import re
import json
from typing import Dict, List, Set, Tuple, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import logging
from itertools import product

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LogicalOperator(Enum):
    """Logical operators for propositional logic"""
    AND = "∧"
    OR = "∨"
    NOT = "¬"
    IMPLIES = "→"
    IFF = "↔"
    NAND = "⊼"
    NOR = "⊽"
    XOR = "⊕"
    AND_TEXT = "and"
    OR_TEXT = "or"
    NOT_TEXT = "not"
    IMPLIES_TEXT = "implies"
    IFF_TEXT = "iff"

class TruthValue(Enum):
    """Truth values"""
    TRUE = True
    FALSE = False

@dataclass
class Proposition:
    """Represents a propositional variable"""
    name: str
    value: Optional[bool] = None
    
    def __str__(self):
        return self.name
    
    def __eq__(self, other):
        if not isinstance(other, Proposition):
            return False
        return self.name == other.name
    
    def __hash__(self):
        return hash(self.name)

@dataclass
class LogicalExpression:
    """Represents a logical expression"""
    operator: Optional[LogicalOperator]
    operands: List[Union['LogicalExpression', Proposition]]
    
    def __str__(self):
        if self.operator is None:
            # This is a single proposition
            return str(self.operands[0]) if self.operands else ""
        
        if self.operator == LogicalOperator.NOT:
            return f"{self.operator.value}{str(self.operands[0])}"
        
        if len(self.operands) == 1:
            return str(self.operands[0])
        
        # Binary operators
        if len(self.operands) == 2:
            return f"({str(self.operands[0])} {self.operator.value} {str(self.operands[1])})"
        
        # Multiple operands (for AND/OR chains)
        operator_str = f" {self.operator.value} "
        return f"({operator_str.join(str(op) for op in self.operands)})"
    
    def get_propositions(self) -> Set[Proposition]:
        """Get all propositions in this expression"""
        props = set()
        for operand in self.operands:
            if isinstance(operand, Proposition):
                props.add(operand)
            elif isinstance(operand, LogicalExpression):
                props.update(operand.get_propositions())
        return props
    
    def evaluate(self, assignment: Dict[Proposition, bool]) -> bool:
        """Evaluate the expression given a truth assignment"""
        if self.operator is None:
            # Single proposition
            prop = self.operands[0]
            return assignment.get(prop, False)
        
        if self.operator == LogicalOperator.NOT:
            return not self.operands[0].evaluate(assignment)
        
        # Evaluate all operands first
        values = [op.evaluate(assignment) for op in self.operands]
        
        # Apply operator
        if self.operator == LogicalOperator.AND:
            return all(values)
        elif self.operator == LogicalOperator.OR:
            return any(values)
        elif self.operator == LogicalOperator.IMPLIES:
            return not values[0] or values[1]
        elif self.operator == LogicalOperator.IFF:
            return values[0] == values[1]
        elif self.operator == LogicalOperator.NAND:
            return not all(values)
        elif self.operator == LogicalOperator.NOR:
            return not any(values)
        elif self.operator == LogicalOperator.XOR:
            return values[0] != values[1]
        else:
            raise ValueError(f"Unknown operator: {self.operator}")

class PropositionalParser:
    """Parser for propositional logic expressions"""
    
    def __init__(self):
        self.operator_precedence = {
            LogicalOperator.NOT: 4,
            LogicalOperator.AND: 3,
            LogicalOperator.OR: 2,
            LogicalOperator.IMPLIES: 1,
            LogicalOperator.IFF: 0,
            LogicalOperator.NAND: 3,
            LogicalOperator.NOR: 2,
            LogicalOperator.XOR: 2
        }
        
        self.token_patterns = [
            (r'∧|and', 'AND'),
            (r'∨|or', 'OR'),
            (r'¬|not', 'NOT'),
            (r'→|implies', 'IMPLIES'),
            (r'↔|iff', 'IFF'),
            (r'⊼|nand', 'NAND'),
            (r'⊽|nor', 'NOR'),
            (r'⊕|xor', 'XOR'),
            (r'\(', 'LPAREN'),
            (r'\)', 'RPAREN'),
            (r'[A-Z][a-zA-Z0-9_]*', 'PROPOSITION'),
            (r'[a-z][a-zA-Z0-9_]*', 'PROPOSITION'),
            (r'\s+', 'WHITESPACE')
        ]
        self.token_regex = '|'.join(f'(?P<{name}>{pattern})' for pattern, name in self.token_patterns)
    
    def tokenize(self, expression: str) -> List[Tuple[str, str]]:
        """Tokenize a propositional logic expression"""
        tokens = []
        for match in re.finditer(self.token_regex, expression):
            token_type = match.lastgroup
            token_value = match.group()
            if token_type != 'WHITESPACE':
                tokens.append((token_type, token_value))
        return tokens
    
    def parse(self, expression: str) -> LogicalExpression:
        """Parse a propositional logic expression"""
        tokens = self.tokenize(expression)
        return self._parse_expression(tokens)
    
    def _parse_expression(self, tokens: List[Tuple[str, str]]) -> LogicalExpression:
        """Parse tokens into a logical expression"""
        # Convert to postfix notation using Shunting Yard algorithm
        postfix = self._shunting_yard(tokens)
        
        # Parse postfix notation
        return self._parse_postfix(postfix)
    
    def _shunting_yard(self, tokens: List[Tuple[str, str]]) -> List[str]:
        """Convert infix to postfix notation using Shunting Yard algorithm"""
        output = []
        operators = []
        
        i = 0
        while i < len(tokens):
            token_type, token_value = tokens[i]
            
            if token_type == 'PROPOSITION':
                output.append(token_value)
            elif token_type in ['AND', 'OR', 'NOT', 'IMPLIES', 'IFF', 'NAND', 'NOR', 'XOR']:
                operator = LogicalOperator(token_value)
                while (operators and operators[-1] != '(' and
                       self.operator_precedence[operators[-1]] >= self.operator_precedence[operator]):
                    output.append(operators.pop())
                operators.append(operator)
            elif token_type == 'LPAREN':
                operators.append('(')
            elif token_type == 'RPAREN':
                while operators and operators[-1] != '(':
                    output.append(operators.pop())
                if operators and operators[-1] == '(':
                    operators.pop()
                else:
                    raise ValueError("Mismatched parentheses")
            
            i += 1
        
        # Pop remaining operators
        while operators:
            op = operators.pop()
            if op == '(':
                raise ValueError("Mismatched parentheses")
            output.append(op)
        
        return output
    
    def _parse_postfix(self, postfix: List[Union[str, LogicalOperator]]) -> LogicalExpression:
        """Parse postfix notation into logical expression"""
        stack = []
        
        for token in postfix:
            if isinstance(token, str):
                # This is a proposition
                prop = Proposition(token)
                stack.append(LogicalExpression(None, [prop]))
            else:
                # This is an operator
                if token == LogicalOperator.NOT:
                    if len(stack) < 1:
                        raise ValueError("NOT operator requires one operand")
                    operand = stack.pop()
                    stack.append(LogicalExpression(token, [operand]))
                else:
                    if len(stack) < 2:
                        raise ValueError(f"{token.value} operator requires two operands")
                    operand2 = stack.pop()
                    operand1 = stack.pop()
                    stack.append(LogicalExpression(token, [operand1, operand2]))
        
        if len(stack) != 1:
            raise ValueError("Invalid expression")
        
        return stack[0]

class TruthTableGenerator:
    """Generator for truth tables"""
    
    def __init__(self):
        self.parser = PropositionalParser()
    
    def generate_truth_table(self, expression: LogicalExpression) -> Dict[str, Any]:
        """Generate truth table for a logical expression"""
        propositions = list(expression.get_propositions())
        propositions.sort(key=lambda p: p.name)
        
        if not propositions:
            return {"error": "No propositions found in expression"}
        
        # Generate all possible truth assignments
        assignments = list(product([False, True], repeat=len(propositions)))
        
        # Evaluate expression for each assignment
        results = []
        for assignment_values in assignments:
            assignment = dict(zip(propositions, assignment_values))
            result = expression.evaluate(assignment)
            
            row = {
                "assignment": {prop.name: value for prop, value in assignment.items()},
                "result": result
            }
            results.append(row)
        
        # Calculate statistics
        true_count = sum(1 for row in results if row["result"])
        false_count = len(results) - true_count
        
        return {
            "expression": str(expression),
            "propositions": [prop.name for prop in propositions],
            "truth_table": results,
            "statistics": {
                "total_rows": len(results),
                "true_count": true_count,
                "false_count": false_count,
                "is_tautology": true_count == len(results),
                "is_contradiction": false_count == len(results),
                "is_contingent": 0 < true_count < len(results)
            }
        }
    
    def generate_from_string(self, expression_str: str) -> Dict[str, Any]:
        """Generate truth table from expression string"""
        try:
            expression = self.parser.parse(expression_str)
            return self.generate_truth_table(expression)
        except Exception as e:
            return {"error": str(e)}

class LogicalEquivalence:
    """Check logical equivalence between expressions"""
    
    def __init__(self):
        self.parser = PropositionalParser()
        self.truth_table_generator = TruthTableGenerator()
    
    def are_equivalent(self, expr1: LogicalExpression, expr2: LogicalExpression) -> bool:
        """Check if two expressions are logically equivalent"""
        # Get all propositions from both expressions
        all_props = expr1.get_propositions() | expr2.get_propositions()
        propositions = list(all_props)
        
        if not propositions:
            return expr1.evaluate({}) == expr2.evaluate({})
        
        # Test all possible assignments
        for assignment_values in product([False, True], repeat=len(propositions)):
            assignment = dict(zip(propositions, assignment_values))
            result1 = expr1.evaluate(assignment)
            result2 = expr2.evaluate(assignment)
            if result1 != result2:
                return False
        
        return True
    
    def are_equivalent_strings(self, expr1_str: str, expr2_str: str) -> Dict[str, Any]:
        """Check equivalence from expression strings"""
        try:
            expr1 = self.parser.parse(expr1_str)
            expr2 = self.parser.parse(expr2_str)
            
            equivalent = self.are_equivalent(expr1, expr2)
            
            return {
                "expression1": expr1_str,
                "expression2": expr2_str,
                "equivalent": equivalent,
                "truth_table1": self.truth_table_generator.generate_truth_table(expr1),
                "truth_table2": self.truth_table_generator.generate_truth_table(expr2)
            }
        except Exception as e:
            return {"error": str(e)}

class NormalFormConverter:
    """Convert expressions to normal forms"""
    
    def __init__(self):
        self.parser = PropositionalParser()
    
    def to_cnf(self, expression: LogicalExpression) -> LogicalExpression:
        """Convert to Conjunctive Normal Form (CNF)"""
        # Eliminate implications and equivalences
        expr = self._eliminate_implications(expression)
        
        # Move NOT inwards (De Morgan's laws)
        expr = self._move_not_inwards(expr)
        
        # Distribute OR over AND
        expr = self._distribute_or_over_and(expr)
        
        return expr
    
    def to_dnf(self, expression: LogicalExpression) -> LogicalExpression:
        """Convert to Disjunctive Normal Form (DNF)"""
        # Eliminate implications and equivalences
        expr = self._eliminate_implications(expression)
        
        # Move NOT inwards (De Morgan's laws)
        expr = self._move_not_inwards(expr)
        
        # Distribute AND over OR
        expr = self._distribute_and_over_or(expr)
        
        return expr
    
    def _eliminate_implications(self, expr: LogicalExpression) -> LogicalExpression:
        """Eliminate → and ↔ operators"""
        if expr.operator is None:
            return expr
        
        if expr.operator == LogicalOperator.IMPLIES:
            # P → Q becomes ¬P ∨ Q
            not_p = LogicalExpression(LogicalOperator.NOT, [expr.operands[0]])
            return LogicalExpression(LogicalOperator.OR, [not_p, expr.operands[1]])
        
        elif expr.operator == LogicalOperator.IFF:
            # P ↔ Q becomes (P ∧ Q) ∨ (¬P ∧ ¬Q)
            p_and_q = LogicalExpression(LogicalOperator.AND, expr.operands)
            not_p = LogicalExpression(LogicalOperator.NOT, [expr.operands[0]])
            not_q = LogicalExpression(LogicalOperator.NOT, [expr.operands[1]])
            not_p_and_not_q = LogicalExpression(LogicalOperator.AND, [not_p, not_q])
            return LogicalExpression(LogicalOperator.OR, [p_and_q, not_p_and_not_q])
        
        else:
            # Recursively process operands
            new_operands = [self._eliminate_implications(op) for op in expr.operands]
            return LogicalExpression(expr.operator, new_operands)
    
    def _move_not_inwards(self, expr: LogicalExpression) -> LogicalExpression:
        """Move NOT operators inwards using De Morgan's laws"""
        if expr.operator is None:
            return expr
        
        if expr.operator == LogicalOperator.NOT:
            operand = expr.operands[0]
            
            if operand.operator is None:
                # NOT of a proposition
                return expr
            
            if operand.operator == LogicalOperator.NOT:
                # Double negation
                return self._move_not_inwards(operand.operands[0])
            
            if operand.operator == LogicalOperator.AND:
                # NOT(P ∧ Q) becomes ¬P ∨ ¬Q
                not_p = LogicalExpression(LogicalOperator.NOT, [operand.operands[0]])
                not_q = LogicalExpression(LogicalOperator.NOT, [operand.operands[1]])
                return LogicalExpression(LogicalOperator.OR, [not_p, not_q])
            
            if operand.operator == LogicalOperator.OR:
                # NOT(P ∨ Q) becomes ¬P ∧ ¬Q
                not_p = LogicalExpression(LogicalOperator.NOT, [operand.operands[0]])
                not_q = LogicalExpression(LogicalOperator.NOT, [operand.operands[1]])
                return LogicalExpression(LogicalOperator.AND, [not_p, not_q])
        
        # Recursively process operands
        new_operands = [self._move_not_inwards(op) for op in expr.operands]
        return LogicalExpression(expr.operator, new_operands)
    
    def _distribute_or_over_and(self, expr: LogicalExpression) -> LogicalExpression:
        """Distribute OR over AND for CNF"""
        if expr.operator is None or expr.operator == LogicalOperator.NOT:
            return expr
        
        if expr.operator == LogicalOperator.OR:
            # Find AND operands
            and_operands = []
            other_operands = []
            
            for op in expr.operands:
                if op.operator == LogicalOperator.AND:
                    and_operands.append(op)
                else:
                    other_operands.append(op)
            
            if and_operands:
                # Distribute: (P ∧ Q) ∨ R becomes (P ∨ R) ∧ (Q ∨ R)
                if len(and_operands) == 1 and len(other_operands) == 1:
                    and_expr = and_operands[0]
                    other_expr = other_operands[0]
                    
                    distributed = []
                    for and_op in and_expr.operands:
                        or_expr = LogicalExpression(LogicalOperator.OR, [and_op, other_expr])
                        distributed.append(self._distribute_or_over_and(or_expr))
                    
                    return LogicalExpression(LogicalOperator.AND, distributed)
        
        # Recursively process operands
        new_operands = [self._distribute_or_over_and(op) for op in expr.operands]
        return LogicalExpression(expr.operator, new_operands)
    
    def _distribute_and_over_or(self, expr: LogicalExpression) -> LogicalExpression:
        """Distribute AND over OR for DNF"""
        if expr.operator is None or expr.operator == LogicalOperator.NOT:
            return expr
        
        if expr.operator == LogicalOperator.AND:
            # Find OR operands
            or_operands = []
            other_operands = []
            
            for op in expr.operands:
                if op.operator == LogicalOperator.OR:
                    or_operands.append(op)
                else:
                    other_operands.append(op)
            
            if or_operands:
                # Distribute: (P ∨ Q) ∧ R becomes (P ∧ R) ∨ (Q ∧ R)
                if len(or_operands) == 1 and len(other_operands) == 1:
                    or_expr = or_operands[0]
                    other_expr = other_operands[0]
                    
                    distributed = []
                    for or_op in or_expr.operands:
                        and_expr = LogicalExpression(LogicalOperator.AND, [or_op, other_expr])
                        distributed.append(self._distribute_and_over_or(and_expr))
                    
                    return LogicalExpression(LogicalOperator.OR, distributed)
        
        # Recursively process operands
        new_operands = [self._distribute_and_over_or(op) for op in expr.operands]
        return LogicalExpression(expr.operator, new_operands)

class PropositionalInference:
    """Inference engine for propositional logic"""
    
    def __init__(self):
        self.parser = PropositionalParser()
        self.equivalence_checker = LogicalEquivalence()
    
    def modus_ponens(self, premise1: str, premise2: str) -> Dict[str, Any]:
        """Apply modus ponens: P, P → Q ⊢ Q"""
        try:
            p_expr = self.parser.parse(premise1)
            impl_expr = self.parser.parse(premise2)
            
            if impl_expr.operator != LogicalOperator.IMPLIES:
                return {"error": "Second premise must be an implication"}
            
            # Check if first premise matches antecedent of implication
            antecedent = impl_expr.operands[0]
            consequent = impl_expr.operands[1]
            
            if self.equivalence_checker.are_equivalent(p_expr, antecedent):
                return {
                    "rule": "Modus Ponens",
                    "premises": [premise1, premise2],
                    "conclusion": str(consequent),
                    "valid": True
                }
            else:
                return {
                    "rule": "Modus Ponens",
                    "premises": [premise1, premise2],
                    "conclusion": None,
                    "valid": False,
                    "error": "First premise does not match antecedent of implication"
                }
        except Exception as e:
            return {"error": str(e)}
    
    def modus_tollens(self, premise1: str, premise2: str) -> Dict[str, Any]:
        """Apply modus tollens: P → Q, ¬Q ⊢ ¬P"""
        try:
            impl_expr = self.parser.parse(premise1)
            not_q_expr = self.parser.parse(premise2)
            
            if impl_expr.operator != LogicalOperator.IMPLIES:
                return {"error": "First premise must be an implication"}
            
            if not_q_expr.operator != LogicalOperator.NOT:
                return {"error": "Second premise must be a negation"}
            
            consequent = impl_expr.operands[1]
            antecedent = impl_expr.operands[0]
            
            # Check if second premise matches negation of consequent
            not_consequent = LogicalExpression(LogicalOperator.NOT, [consequent])
            
            if self.equivalence_checker.are_equivalent(not_q_expr, not_consequent):
                not_antecedent = LogicalExpression(LogicalOperator.NOT, [antecedent])
                return {
                    "rule": "Modus Tollens",
                    "premises": [premise1, premise2],
                    "conclusion": str(not_antecedent),
                    "valid": True
                }
            else:
                return {
                    "rule": "Modus Tollens",
                    "premises": [premise1, premise2],
                    "conclusion": None,
                    "valid": False,
                    "error": "Second premise does not match negation of consequent"
                }
        except Exception as e:
            return {"error": str(e)}

# Example usage and testing
if __name__ == "__main__":
    # Create parser
    parser = PropositionalParser()
    
    # Test parsing
    test_expr = "(P ∧ Q) → R"
    parsed = parser.parse(test_expr)
    print(f"Parsed: {parsed}")
    
    # Create truth table generator
    tt_gen = TruthTableGenerator()
    truth_table = tt_gen.generate_from_string(test_expr)
    print(f"Truth table: {json.dumps(truth_table, indent=2)}")
    
    # Test equivalence
    equiv_checker = LogicalEquivalence()
    equiv_result = equiv_checker.are_equivalent_strings(
        "P → Q", "¬P ∨ Q"
    )
    print(f"Equivalence: {json.dumps(equiv_result, indent=2)}")
    
    # Test inference
    inference = PropositionalInference()
    mp_result = inference.modus_ponens("P", "P → Q")
    print(f"Modus Ponens: {json.dumps(mp_result, indent=2)}")
    
    # Test normal form conversion
    nf_converter = NormalFormConverter()
    cnf = nf_converter.to_cnf(parsed)
    print(f"CNF: {cnf}")
    
    dnf = nf_converter.to_dnf(parsed)
    print(f"DNF: {dnf}")