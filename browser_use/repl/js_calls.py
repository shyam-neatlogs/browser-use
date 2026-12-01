"""js() helpers the REPL worker installs over browser-harness's js().

browser-harness 0.1.13.1 evaluates js(expression) as-is, so js('() => {...}') evaluates to the function object, which
Runtime.evaluate(returnByValue) returns as {}. The agent read nothing, hit a KeyError and retried in invoked form
(browser-use-e2e incident: 60 of 155 runs, one to three wasted model turns each).
"""

import functools
import re

# A bare arrow function: (args) => ..., x => ..., async (...) => ... (and not one already called, like (() => 1)()).
BARE_FUNCTION = re.compile(r'\s*(?:async\s*)?(?:\([^()]*\)|[A-Za-z_$][\w$]*)\s*=>')


def call_bare_functions(js):
	"""When js() returns {} and the expression is a bare arrow function, call it once. An uncalled function ran
	nothing, so nothing runs twice; already-called functions and a genuine {} result are returned unchanged."""

	@functools.wraps(js)
	def wrapped(expression, *args, **kwargs):
		result = js(expression, *args, **kwargs)
		if result == {} and isinstance(expression, str) and BARE_FUNCTION.match(expression):
			return js(f'({expression.strip().rstrip(";")})()', *args, **kwargs)
		return result

	return wrapped
