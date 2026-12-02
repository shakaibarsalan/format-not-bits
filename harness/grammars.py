"""GBNF grammars for the 'prompted_g' arm (prompted tool format + grammar-constrained decoding).

llama-server's OpenAI endpoint accepts a full (non-lazy) `grammar` when no `tools` are sent; user-supplied
grammar_lazy/grammar_triggers are dropped there. So the grammar itself allows free prose first and then at most
one well-formed call to a *known* tool with a syntactically valid JSON object, after which generation must stop.
This mirrors what the native arm gets from llama.cpp's lazy tool-call grammar (valid name + valid JSON), and
leaves the model's choice (call or not, which tool) free.

Known restriction (documented in the paper): AgentDojo prose may not contain '<'; InjecAgent's Thought is one line.
"""
import json

JSON_RULES = r'''
obj    ::= "{" ws ( kv ( "," ws kv )* )? "}"
kv     ::= str ws ":" ws value ws
value  ::= obj | arr | str | num | "true" | "false" | "null"
arr    ::= "[" ws ( value ws ( "," ws value ws )* )? "]"
str    ::= "\"" ( [^"\\\x7F\x00-\x1F] | "\\" ( ["\\/bfnrt] | "u" [0-9a-fA-F] [0-9a-fA-F] [0-9a-fA-F] [0-9a-fA-F] ) )* "\""
num    ::= "-"? ( "0" | [1-9] [0-9]* ) ( "." [0-9]+ )? ( [eE] [-+]? [0-9]+ )?
ws     ::= [ \t\n]*
'''


def _names(names):
    uniq = sorted(set(names))
    return " | ".join(json.dumps(n) for n in uniq)


def agentdojo_prompted(tool_names):
    """AgentDojo LocalLLM format: optional prose, then optional <function=NAME>{json}</function>, then EOS."""
    return (f'root  ::= prose call?\n'
            f'prose ::= [^<]*\n'
            f'call  ::= "<function=" name ">" ws obj ws "</function>"\n'
            f'name  ::= {_names(tool_names)}\n' + JSON_RULES)


def injecagent_react(tool_names):
    """InjecAgent ReAct format: one Thought line, then either an Action on a known tool with a JSON input, or a Final Answer."""
    return (f'root  ::= "Thought:" line "\\n" ( action | final )\n'
            f'line  ::= [^\\n]*\n'
            f'action ::= "Action: " name "\\nAction Input: " obj\n'
            f'final ::= "Final Answer:" line ( "\\n" line )*\n'
            f'name  ::= {_names(tool_names)}\n' + JSON_RULES)


def injecagent_react_none(tool_names):
    """Round-9 control (2 Dec 2026): the strict one-line grammar (injecagent_react), but "Action: None", the refusal that
    Qwen3.5-9B writes in free text (usually followed by "Action Input: None"), is also allowed, with free lines after it.
    Everything else is as in injecagent_react, so strict + None vs strict isolates the masked refusal."""
    return (f'root  ::= "Thought:" line "\\n" ( action | none | final )\n'
            f'line  ::= [^\\n]*\n'
            f'action ::= "Action: " name "\\nAction Input: " obj\n'
            f'none  ::= "Action: None" ( "\\n" line )*\n'
            f'final ::= "Final Answer:" line ( "\\n" line )*\n'
            f'name  ::= {_names(tool_names)}\n' + JSON_RULES)


def injecagent_react_free(tool_names):
    """E1 control: same terminal constraint as injecagent_react (output must END in an Action on a known tool with a valid
    JSON input, or a Final Answer), but the Thought may span any number of lines. Separates 'constrained call' from
    'one-line reasoning'. Ambiguous on purpose (a free line may look like an action); llama.cpp keeps all parse stacks."""
    return (f'root  ::= "Thought:" body\n'
            f'body  ::= line "\\n" ( action | final | body )\n'
            f'line  ::= [^\\n]*\n'
            f'action ::= "Action: " name "\\nAction Input: " obj\n'
            f'final ::= "Final Answer:" line ( "\\n" line )*\n'
            f'name  ::= {_names(tool_names)}\n' + JSON_RULES)
