"""
Educational Tools for LearnGPT
Math solver, unit checker, formula library, and other educational utilities
"""

import sympy as sp
from sympy import symbols, solve, simplify, expand, factor
from typing import Dict, List, Optional, Tuple, Any
import re
import json
import math

class MathSolver:
    """Mathematical problem solver using SymPy"""
    
    def __init__(self):
        self.x, self.y, self.z = symbols('x y z')
        self.a, self.b, self.c = symbols('a b c')
    
    def solve_equation(self, equation_str: str, variable: str = 'x') -> Dict:
        """
        Solve mathematical equations
        
        Args:
            equation_str: String representation of equation
            variable: Variable to solve for
            
        Returns:
            Dict with solution and steps
        """
        try:
            # Parse equation
            equation = self._parse_equation(equation_str)
            
            # Solve
            solutions = solve(equation, variable)
            
            # Format solutions
            formatted_solutions = []
            for sol in solutions:
                if sol.is_real:
                    formatted_solutions.append(float(sol))
                else:
                    formatted_solutions.append(str(sol))
            
            return {
                "success": True,
                "solutions": formatted_solutions,
                "steps": self._generate_solution_steps(equation_str, variable),
                "equation_type": self._classify_equation(equation_str)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "solutions": [],
                "steps": []
            }
    
    def _parse_equation(self, equation_str: str):
        """Parse equation string to SymPy expression"""
        # Clean up the equation
        equation_str = equation_str.replace('=', '-(') + ')'
        equation_str = equation_str.replace('^', '**')
        
        # Handle common mathematical functions
        equation_str = re.sub(r'sin\(', 'sp.sin(', equation_str)
        equation_str = re.sub(r'cos\(', 'sp.cos(', equation_str)
        equation_str = re.sub(r'tan\(', 'sp.tan(', equation_str)
        equation_str = re.sub(r'sqrt\(', 'sp.sqrt(', equation_str)
        
        # Evaluate the expression
        return eval(equation_str, {"sp": sp, "x": self.x, "y": self.y, "z": self.z})
    
    def _classify_equation(self, equation_str: str) -> str:
        """Classify the type of equation"""
        if '^2' in equation_str or '**2' in equation_str:
            return "quadratic"
        elif '^3' in equation_str or '**3' in equation_str:
            return "cubic"
        elif 'sin' in equation_str or 'cos' in equation_str or 'tan' in equation_str:
            return "trigonometric"
        else:
            return "linear"
    
    def _generate_solution_steps(self, equation_str: str, variable: str) -> List[str]:
        """Generate step-by-step solution"""
        steps = []
        
        # Step 1: Identify equation type
        eq_type = self._classify_equation(equation_str)
        steps.append(f"1. This is a {eq_type} equation")
        
        # Step 2: Standard form
        steps.append(f"2. Rewrite in standard form: {equation_str}")
        
        # Step 3: Method
        if eq_type == "quadratic":
            steps.append("3. Use quadratic formula or factoring")
        elif eq_type == "linear":
            steps.append("3. Isolate the variable")
        elif eq_type == "trigonometric":
            steps.append("3. Use trigonometric identities")
        
        return steps
    
    def calculate_expression(self, expression: str) -> Dict:
        """Calculate the value of a mathematical expression"""
        try:
            # Clean expression
            expression = expression.replace('^', '**')
            expression = re.sub(r'sin\(', 'math.sin(', expression)
            expression = re.sub(r'cos\(', 'math.cos(', expression)
            expression = re.sub(r'tan\(', 'math.tan(', expression)
            expression = re.sub(r'sqrt\(', 'math.sqrt(', expression)
            
            # Evaluate
            result = eval(expression, {"math": math})
            
            return {
                "success": True,
                "result": result,
                "expression": expression
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "result": None
            }

class UnitChecker:
    """Unit conversion and validation tool"""
    
    def __init__(self):
        self.units = {
            "length": {
                "m": 1.0,
                "cm": 0.01,
                "mm": 0.001,
                "km": 1000.0,
                "in": 0.0254,
                "ft": 0.3048
            },
            "mass": {
                "kg": 1.0,
                "g": 0.001,
                "mg": 0.000001,
                "lb": 0.453592
            },
            "time": {
                "s": 1.0,
                "min": 60.0,
                "h": 3600.0,
                "ms": 0.001
            },
            "area": {
                "m²": 1.0,
                "cm²": 0.0001,
                "km²": 1000000.0
            },
            "volume": {
                "m³": 1.0,
                "cm³": 0.000001,
                "L": 0.001,
                "mL": 0.000001
            }
        }
    
    def convert_units(self, value: float, from_unit: str, to_unit: str) -> Dict:
        """Convert between units"""
        try:
            # Find the category
            category = None
            for cat, units in self.units.items():
                if from_unit in units and to_unit in units:
                    category = cat
                    break
            
            if not category:
                return {
                    "success": False,
                    "error": f"Cannot convert between {from_unit} and {to_unit}"
                }
            
            # Convert to base unit, then to target unit
            base_value = value * self.units[category][from_unit]
            result = base_value / self.units[category][to_unit]
            
            return {
                "success": True,
                "result": result,
                "conversion": f"{value} {from_unit} = {result:.6f} {to_unit}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def validate_units(self, expression: str) -> Dict:
        """Validate units in a mathematical expression"""
        # Extract units from expression
        unit_pattern = r'\b[a-zA-Z²³]+'
        units = re.findall(unit_pattern, expression)
        
        # Check for consistency
        unit_categories = {}
        for unit in units:
            for category, unit_dict in self.units.items():
                if unit in unit_dict:
                    if category not in unit_categories:
                        unit_categories[category] = []
                    unit_categories[category].append(unit)
                    break
        
        return {
            "units_found": units,
            "categories": unit_categories,
            "is_consistent": len(unit_categories) <= 1
        }

class FormulaLibrary:
    """Library of mathematical and scientific formulas"""
    
    def __init__(self):
        self.formulas = {
            "math": {
                "quadratic_formula": {
                    "formula": "x = (-b ± √(b² - 4ac)) / (2a)",
                    "description": "Solution to quadratic equation ax² + bx + c = 0",
                    "variables": ["a", "b", "c"]
                },
                "pythagorean_theorem": {
                    "formula": "a² + b² = c²",
                    "description": "For right triangles, where c is the hypotenuse",
                    "variables": ["a", "b", "c"]
                },
                "area_circle": {
                    "formula": "A = πr²",
                    "description": "Area of a circle with radius r",
                    "variables": ["r"]
                }
            },
            "physics": {
                "newton_second_law": {
                    "formula": "F = ma",
                    "description": "Force equals mass times acceleration",
                    "variables": ["F", "m", "a"]
                },
                "kinetic_energy": {
                    "formula": "KE = ½mv²",
                    "description": "Kinetic energy of an object",
                    "variables": ["m", "v"]
                },
                "gravitational_potential": {
                    "formula": "PE = mgh",
                    "description": "Gravitational potential energy",
                    "variables": ["m", "g", "h"]
                }
            },
            "chemistry": {
                "density": {
                    "formula": "ρ = m/V",
                    "description": "Density equals mass divided by volume",
                    "variables": ["ρ", "m", "V"]
                },
                "molarity": {
                    "formula": "M = n/V",
                    "description": "Molarity equals moles divided by volume in liters",
                    "variables": ["M", "n", "V"]
                }
            }
        }
    
    def get_formula(self, subject: str, formula_name: str) -> Optional[Dict]:
        """Get a specific formula"""
        return self.formulas.get(subject, {}).get(formula_name)
    
    def search_formulas(self, query: str) -> List[Dict]:
        """Search for formulas by keyword"""
        results = []
        query_lower = query.lower()
        
        for subject, subject_formulas in self.formulas.items():
            for name, formula in subject_formulas.items():
                if (query_lower in name.lower() or 
                    query_lower in formula["description"].lower()):
                    results.append({
                        "subject": subject,
                        "name": name,
                        **formula
                    })
        
        return results
    
    def solve_formula(self, formula_name: str, subject: str, 
                     known_values: Dict[str, float]) -> Dict:
        """Solve a formula given known values"""
        formula = self.get_formula(subject, formula_name)
        if not formula:
            return {"success": False, "error": "Formula not found"}
        
        try:
            # Create symbolic variables
            variables = {}
            for var in formula["variables"]:
                variables[var] = symbols(var)
            
            # Parse formula
            formula_expr = formula["formula"].replace("=", "-(") + ")"
            expr = eval(formula_expr, variables)
            
            # Substitute known values
            for var, value in known_values.items():
                if var in variables:
                    expr = expr.subs(variables[var], value)
            
            # Solve for remaining variables
            unknown_vars = [var for var in formula["variables"] if var not in known_values]
            
            if len(unknown_vars) == 1:
                solution = solve(expr, variables[unknown_vars[0]])
                return {
                    "success": True,
                    "unknown_variable": unknown_vars[0],
                    "solution": float(solution[0]) if solution else None
                }
            else:
                return {
                    "success": False,
                    "error": f"Need exactly one unknown variable, found {len(unknown_vars)}"
                }
                
        except Exception as e:
            return {"success": False, "error": str(e)}

class CodeRunner:
    """Simple code execution for educational purposes"""
    
    def __init__(self):
        self.safe_globals = {
            "__builtins__": {
                "print": print,
                "len": len,
                "range": range,
                "sum": sum,
                "min": min,
                "max": max,
                "abs": abs,
                "round": round,
                "int": int,
                "float": float,
                "str": str,
                "list": list,
                "dict": dict,
                "tuple": tuple,
                "set": set
            }
        }
    
    def run_python(self, code: str, timeout: int = 5) -> Dict:
        """Run Python code safely"""
        import subprocess
        import tempfile
        import os
        
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Run with timeout
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            # Clean up
            os.unlink(temp_file)
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "return_code": result.returncode
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Code execution timed out",
                "output": "",
                "return_code": -1
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "output": "",
                "return_code": -1
            }

# Global tool instances
math_solver = MathSolver()
unit_checker = UnitChecker()
formula_library = FormulaLibrary()
code_runner = CodeRunner()

def get_tools() -> Dict:
    """Get all available tools"""
    return {
        "math_solver": math_solver,
        "unit_checker": unit_checker,
        "formula_library": formula_library,
        "code_runner": code_runner
    }
