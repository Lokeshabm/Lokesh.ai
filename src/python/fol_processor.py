"""
First-Order Logic (FOL) Processing Module for Lokesh.ai

This module provides comprehensive FOL processing capabilities including:
- Parsing FOL expressions
- Logical inference
- Unification algorithm
- Resolution principle
- Knowledge base management
"""

import re
import json
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Quantifier(Enum):
    """Quantifiers for FOL"""
    UNIVERSAL = "∀"
    EXISTENTIAL = "∃"
    FORALL = "forall"
    EXISTS = "exists"

class LogicalOperator(Enum):
    """Logical operators for FOL"""
    AND = "∧"
    OR = "∨"
    NOT = "¬"
    IMPLIES = "→"
    IFF = "↔"
    AND_TEXT = "and"
    OR_TEXT = "or"
    NOT_TEXT = "not"
    IMPLIES_TEXT = "implies"
    IFF_TEXT = "iff"

@dataclass
class Term:
    """Represents a term in FOL (variable, constant, or function)"""
    name: str
    is_variable: bool = False
    arguments: List['Term'] = None
    
    def __post_init__(self):
        if self.arguments is None:
            self.arguments = []
    
    def __str__(self):
        if self.arguments:
            return f"{self.name}({', '.join(str(arg) for arg in self.arguments)})"
        return self.name
    
    def __eq__(self, other):
        if not isinstance(other, Term):
            return False
        return (self.name == other.name and 
                self.is_variable == other.is_variable and 
                self.arguments == other.arguments)
    
    def get_variables(self) -> Set[str]:
        """Get all variables in this term"""
        variables = set()
        if self.is_variable:
            variables.add(self.name)
        for arg in self.arguments:
            variables.update(arg.get_variables())
        return variables

@dataclass
class Predicate:
    """Represents a predicate in FOL"""
    name: str
    arguments: List[Term]
    negated: bool = False
    
    def __str__(self):
        prefix = "¬" if self.negated else ""
        if self.arguments:
            return f"{prefix}{self.name}({', '.join(str(arg) for arg in self.arguments)})"
        return f"{prefix}{self.name}"
    
    def __eq__(self, other):
        if not isinstance(other, Predicate):
            return False
        return (self.name == other.name and 
                self.arguments == other.arguments and 
                self.negated == other.negated)
    
    def get_variables(self) -> Set[str]:
        """Get all variables in this predicate"""
        variables = set()
        for arg in self.arguments:
            variables.update(arg.get_variables())
        return variables

@dataclass
class Formula:
    """Represents a FOL formula"""
    quantifiers: List[Tuple[Quantifier, str]]
    predicates: List[Predicate]
    operator: Optional[LogicalOperator] = None
    
    def __str__(self):
        quantifier_str = ""
        for quantifier, var in self.quantifiers:
            quantifier_str += f"{quantifier.value}{var} "
        
        if len(self.predicates) == 1:
            predicate_str = str(self.predicates[0])
        else:
            if self.operator:
                op_str = f" {self.operator.value} "
                predicate_str = f" {op_str} ".join(str(p) for p in self.predicates)
            else:
                predicate_str = ", ".join(str(p) for p in self.predicates)
        
        return f"{quantifier_str}({predicate_str})" if quantifier_str else predicate_str
    
    def get_variables(self) -> Set[str]:
        """Get all variables in this formula"""
        variables = set()
        for _, var in self.quantifiers:
            variables.add(var)
        for predicate in self.predicates:
            variables.update(predicate.get_variables())
        return variables

class FOLParser:
    """Parser for FOL expressions"""
    
    def __init__(self):
        self.token_patterns = [
            (r'∀|∃|forall|exists', 'QUANTIFIER'),
            (r'∧|and', 'AND'),
            (r'∨|or', 'OR'),
            (r'¬|not', 'NOT'),
            (r'→|implies', 'IMPLIES'),
            (r'↔|iff', 'IFF'),
            (r'\(', 'LPAREN'),
            (r'\)', 'RPAREN'),
            (r',', 'COMMA'),
            (r'[a-z][a-zA-Z0-9_]*', 'IDENTIFIER'),
            (r'[A-Z][a-zA-Z0-9_]*', 'CONSTANT'),
            (r'\s+', 'WHITESPACE')
        ]
        self.token_regex = '|'.join(f'(?P<{name}>{pattern})' for pattern, name in self.token_patterns)
    
    def tokenize(self, expression: str) -> List[Tuple[str, str]]:
        """Tokenize a FOL expression"""
        tokens = []
        for match in re.finditer(self.token_regex, expression):
            token_type = match.lastgroup
            token_value = match.group()
            if token_type != 'WHITESPACE':
                tokens.append((token_type, token_value))
        return tokens
    
    def parse(self, expression: str) -> Formula:
        """Parse a FOL expression into a Formula object"""
        tokens = self.tokenize(expression)
        return self._parse_formula(tokens)
    
    def _parse_formula(self, tokens: List[Tuple[str, str]]) -> Formula:
        """Parse tokens into a Formula"""
        quantifiers = []
        predicates = []
        operator = None
        
        i = 0
        while i < len(tokens):
            token_type, token_value = tokens[i]
            
            if token_type == 'QUANTIFIER':
                if i + 1 < len(tokens) and tokens[i + 1][0] == 'IDENTIFIER':
                    quantifier = Quantifier.UNIVERSAL if token_value in ['∀', 'forall'] else Quantifier.EXISTENTIAL
                    var_name = tokens[i + 1][1]
                    quantifiers.append((quantifier, var_name))
                    i += 2
                else:
                    raise ValueError(f"Expected variable after quantifier {token_value}")
            
            elif token_type in ['IDENTIFIER', 'CONSTANT']:
                predicate, new_i = self._parse_predicate(tokens, i)
                predicates.append(predicate)
                i = new_i
            
            elif token_type in ['AND', 'OR', 'IMPLIES', 'IFF']:
                operator_map = {
                    'AND': LogicalOperator.AND,
                    'OR': LogicalOperator.OR,
                    'IMPLIES': LogicalOperator.IMPLIES,
                    'IFF': LogicalOperator.IFF
                }
                operator = operator_map[token_type]
                i += 1
            
            elif token_type == 'NOT':
                # Handle negation
                if i + 1 < len(tokens) and tokens[i + 1][0] in ['IDENTIFIER', 'CONSTANT']:
                    predicate, new_i = self._parse_predicate(tokens, i + 1)
                    predicate.negated = True
                    predicates.append(predicate)
                    i = new_i
                else:
                    raise ValueError("Expected predicate after NOT")
            
            else:
                i += 1
        
        return Formula(quantifiers, predicates, operator)
    
    def _parse_predicate(self, tokens: List[Tuple[str, str]], start: int) -> Tuple[Predicate, int]:
        """Parse a predicate from tokens"""
        if start >= len(tokens) or tokens[start][0] not in ['IDENTIFIER', 'CONSTANT']:
            raise ValueError("Expected predicate name")
        
        predicate_name = tokens[start][1]
        i = start + 1
        arguments = []
        
        if i < len(tokens) and tokens[i][0] == 'LPAREN':
            i += 1
            # Parse arguments
            while i < len(tokens) and tokens[i][0] != 'RPAREN':
                if tokens[i][0] in ['IDENTIFIER', 'CONSTANT']:
                    term_name = tokens[i][1]
                    is_variable = tokens[i][0] == 'IDENTIFIER'
                    
                    # Check for function arguments
                    if i + 1 < len(tokens) and tokens[i + 1][0] == 'LPAREN':
                        # This is a function
                        func_args = []
                        i += 2
                        while i < len(tokens) and tokens[i][0] != 'RPAREN':
                            if tokens[i][0] in ['IDENTIFIER', 'CONSTANT']:
                                func_args.append(Term(tokens[i][1], tokens[i][0] == 'IDENTIFIER'))
                            i += 1
                        term = Term(term_name, is_variable, func_args)
                        i += 1
                    else:
                        term = Term(term_name, is_variable)
                        i += 1
                    
                    arguments.append(term)
                    
                    if i < len(tokens) and tokens[i][0] == 'COMMA':
                        i += 1
                
                i += 1
        
        return Predicate(predicate_name, arguments), i

class Unification:
    """Unification algorithm for FOL"""
    
    @staticmethod
    def unify(term1: Term, term2: Term, substitution: Dict[str, Term] = None) -> Optional[Dict[str, Term]]:
        """Unify two terms and return substitution"""
        if substitution is None:
            substitution = {}
        
        logger.debug(f"Unifying {term1} and {term2}")
        
        # If terms are identical, return current substitution
        if term1 == term2:
            return substitution
        
        # If first term is a variable
        if term1.is_variable:
            return Unification._unify_variable(term1, term2, substitution)
        
        # If second term is a variable
        if term2.is_variable:
            return Unification._unify_variable(term2, term1, substitution)
        
        # If both are complex terms with different names, unification fails
        if term1.name != term2.name or len(term1.arguments) != len(term2.arguments):
            return None
        
        # Recursively unify arguments
        for arg1, arg2 in zip(term1.arguments, term2.arguments):
            result = Unification.unify(arg1, arg2, substitution)
            if result is None:
                return None
            substitution = result
        
        return substitution
    
    @staticmethod
    def _unify_variable(var: Term, term: Term, substitution: Dict[str, Term]) -> Optional[Dict[str, Term]]:
        """Helper method to unify a variable with a term"""
        # If variable is already in substitution, apply substitution first
        if var.name in substitution:
            return Unification.unify(substitution[var.name], term, substitution)
        
        # Check if term contains the variable (occurs check)
        if Unification._occurs_check(var, term):
            return None
        
        # Add substitution
        substitution[var.name] = term
        return substitution
    
    @staticmethod
    def _occurs_check(var: Term, term: Term) -> bool:
        """Check if variable occurs in term (prevents infinite loops)"""
        if var.name == term.name and not term.is_variable:
            return True
        
        for arg in term.arguments:
            if Unification._occurs_check(var, arg):
                return True
        
        return False

class Resolution:
    """Resolution principle for FOL inference"""
    
    def __init__(self):
        self.parser = FOLParser()
    
    def resolve(self, clause1: List[Predicate], clause2: List[Predicate]) -> List[List[Predicate]]:
        """Apply resolution to two clauses"""
        resolvents = []
        
        for pred1 in clause1:
            for pred2 in clause2:
                # Check if predicates can be resolved (one is negation of the other)
                if (pred1.name == pred2.name and 
                    pred1.negated != pred2.negated):
                    
                    # Try to unify
                    substitution = self._try_unify(pred1, pred2)
                    if substitution is not None:
                        # Create resolvent
                        resolvent = self._create_resolvent(clause1, clause2, pred1, pred2, substitution)
                        resolvents.append(resolvent)
        
        return resolvents
    
    def _try_unify(self, pred1: Predicate, pred2: Predicate) -> Optional[Dict[str, Term]]:
        """Try to unify two predicates"""
        if len(pred1.arguments) != len(pred2.arguments):
            return None
        
        substitution = {}
        for arg1, arg2 in zip(pred1.arguments, pred2.arguments):
            result = Unification.unify(arg1, arg2, substitution)
            if result is None:
                return None
            substitution = result
        
        return substitution
    
    def _create_resolvent(self, clause1: List[Predicate], clause2: List[Predicate], 
                         pred1: Predicate, pred2: Predicate, 
                         substitution: Dict[str, Term]) -> List[Predicate]:
        """Create resolvent clause"""
        resolvent = []
        
        # Add remaining predicates from clause1 (except pred1)
        for pred in clause1:
            if pred != pred1:
                new_pred = self._apply_substitution(pred, substitution)
                resolvent.append(new_pred)
        
        # Add remaining predicates from clause2 (except pred2)
        for pred in clause2:
            if pred != pred2:
                new_pred = self._apply_substitution(pred, substitution)
                resolvent.append(new_pred)
        
        return resolvent
    
    def _apply_substitution(self, predicate: Predicate, substitution: Dict[str, Term]) -> Predicate:
        """Apply substitution to a predicate"""
        new_args = []
        for arg in predicate.arguments:
            new_arg = self._apply_substitution_to_term(arg, substitution)
            new_args.append(new_arg)
        
        return Predicate(predicate.name, new_args, predicate.negated)
    
    def _apply_substitution_to_term(self, term: Term, substitution: Dict[str, Term]) -> Term:
        """Apply substitution to a term"""
        if term.is_variable and term.name in substitution:
            return substitution[term.name]
        
        new_args = []
        for arg in term.arguments:
            new_arg = self._apply_substitution_to_term(arg, substitution)
            new_args.append(new_arg)
        
        return Term(term.name, term.is_variable, new_args)

class KnowledgeBase:
    """Knowledge base for storing and managing FOL formulas"""
    
    def __init__(self):
        self.facts: List[Formula] = []
        self.rules: List[Formula] = []
        self.parser = FOLParser()
    
    def add_fact(self, formula: Formula):
        """Add a fact to the knowledge base"""
        self.facts.append(formula)
        logger.info(f"Added fact: {formula}")
    
    def add_rule(self, formula: Formula):
        """Add a rule to the knowledge base"""
        self.rules.append(formula)
        logger.info(f"Added rule: {formula}")
    
    def add_fact_from_string(self, fact_string: str):
        """Add a fact from string representation"""
        formula = self.parser.parse(fact_string)
        self.add_fact(formula)
    
    def add_rule_from_string(self, rule_string: str):
        """Add a rule from string representation"""
        formula = self.parser.parse(rule_string)
        self.add_rule(formula)
    
    def query(self, query_string: str) -> Dict[str, Any]:
        """Query the knowledge base"""
        query = self.parser.parse(query_string)
        logger.info(f"Querying: {query}")
        
        # Simple query processing (can be enhanced with resolution)
        results = []
        for fact in self.facts:
            if self._matches_query(fact, query):
                results.append(fact)
        
        return {
            "query": str(query),
            "results": [str(result) for result in results],
            "count": len(results),
            "success": len(results) > 0
        }
    
    def _matches_query(self, fact: Formula, query: Formula) -> bool:
        """Check if a fact matches the query"""
        # Simple matching - can be enhanced with unification
        if len(fact.predicates) != len(query.predicates):
            return False
        
        for fact_pred, query_pred in zip(fact.predicates, query.predicates):
            if fact_pred.name != query_pred.name:
                return False
            if len(fact_pred.arguments) != len(query_pred.arguments):
                return False
        
        return True
    
    def to_json(self) -> str:
        """Convert knowledge base to JSON"""
        return json.dumps({
            "facts": [str(fact) for fact in self.facts],
            "rules": [str(rule) for rule in self.rules],
            "metadata": {
                "fact_count": len(self.facts),
                "rule_count": len(self.rules)
            }
        }, indent=2)
    
    def from_json(self, json_str: str):
        """Load knowledge base from JSON"""
        data = json.loads(json_str)
        
        for fact_str in data.get("facts", []):
            self.add_fact_from_string(fact_str)
        
        for rule_str in data.get("rules", []):
            self.add_rule_from_string(rule_str)

# Example usage and testing
if __name__ == "__main__":
    # Create knowledge base
    kb = KnowledgeBase()
    
    # Add some facts
    kb.add_fact_from_string("Man(Socrates)")
    kb.add_fact_from_string("Mortal(Socrates)")
    kb.add_fact_from_string("Man(Plato)")
    
    # Add a rule
    kb.add_rule_from_string("forall x (Man(x) → Mortal(x))")
    
    # Query the knowledge base
    result = kb.query("Mortal(Socrates)")
    print("Query Result:", json.dumps(result, indent=2))
    
    # Test parsing
    parser = FOLParser()
    test_formula = parser.parse("forall x (Man(x) → Mortal(x))")
    print("Parsed Formula:", test_formula)
    
    # Test unification
    term1 = Term("x", is_variable=True)
    term2 = Term("Socrates", is_variable=False)
    substitution = Unification.unify(term1, term2)
    print("Unification Result:", substitution)