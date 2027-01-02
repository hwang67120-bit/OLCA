"""Ask for a complete callable with exactly the prescribed signature on reserve tasks.
Only the original OLCA extractor is allowed to obtain a body from the response.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import teacher

def complete(row,lang,hint,k):
    tid=lang+'-'+row['task']
    props=teacher.LAB/sys.argv[1]/'source/tasks'/tid/'task.properties'
    signature=next(line.split('=',1)[1] for line in props.read_text().splitlines() if line.startswith('signature='))
    rules=('Use only simple loops, primitive int variables, Math.abs, Math.min, Math.max, input.get(i), input.size() and if needed a HashSet or HashMap. java.util.* is already imported. No streams or imports. No class wrapper.' if lang=='java'
           else 'Use only built-in functions and loops. No imports. Parameter is called values.')
    text='Implement this '+lang+' function using the exact signature below. Return the computed result explicitly using return. Never change the input.\n'+signature+'\nRequirement: '+row['rule']+'\nMethod: '+hint+'\nInput length 1..9. Each integer is between -6 and 6. Indices start at zero. '+rules
    if k==1:text+='\nUse exhaustive enumeration when needed. Include all boundary cases. Follow the exact signature.'
    if k==2:text+='\nUse the simplest solution with explicit iteration. Check zero and negatives. Do not include comments or a test.'
    return [dict(role='system',content='Return one '+lang+' fenced code block containing the complete function with the required signature. No further text.'),dict(role='user',content=text)]

if __name__=='__main__':
    teacher.prompt=complete
    teacher.main()
