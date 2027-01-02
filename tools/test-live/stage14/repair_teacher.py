"""Teacher-only natural language guidance. No fixtures, responses or student prompts."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from repair_prepare import REPAIR,KEYS
import teacher

HINTS={
'R0008':('Keep a left and a right index. While left is at most right, append the left item and increase left. Only if left is STILL at most right, append the right item and decrease right. A middle item is used once.',
         'Loop over the output positions, starting at zero. At even positions take the next unused left item. At odd positions take the next unused right item. The result length equals the original length.'),
'R0013':('For each item, restart a second loop at index zero and scan until the first equal value. Append the matching INDEX and immediately break the inner loop. Duplicates have the same first index.',
         'For each index start the search at the first element of the whole input, including the current position in the search. Convert values to primitive integers for comparison. Output one index per input element.'),
'R0014':('For each position set its distance to zero. Scan previous positions backwards starting immediately before this one. On first equal value set distance to current index minus the matching index, then break. Append distance once after the search.',
         'For each index scan all earlier indices forward. For every equal element overwrite the distance with the current index minus that earlier index. Keep zero if none matched.'),
'R0018':('Start the current count at one. Iterate from the second item. If it equals its predecessor increment the count. Otherwise append the count and reset to one. Always append the final count after the loop, even for a singleton.',
         'Use a while loop over runs. Start a run at the next unused index and advance to the first unequal item or end. Append just the number of positions consumed for that run.'),
'R0019':('Start at the second element. Compare the current value and its immediate predecessor at every step and append their maximum. Advance one position, so pairs overlap. For one item return the empty list.',
         'Loop over start indices from zero up to but excluding length minus one. Append the larger integer at the start and at the next position. Never use the previous output in comparisons.'),
'R0020':('First find the global smallest and largest integers over the entire list. Then in another pass append a value only if it is strictly greater than the minimum AND strictly less than the maximum. All tied extremes must disappear.',
         'First compute global bounds from the input. Traverse the input in order. Skip a value if it equals either bound. Keep every other occurrence, including duplicates. Equal bounds mean an empty output.'),
'R0021':('For each start index in increasing order reset a sum to zero. Inner loop from that index through the LAST element inclusive. Append the sum once after the inner loop ends. Output length equals input length.',
         'First compute the total of all values. In a second left-to-right traversal, append current total BEFORE subtracting the current element. Output has one suffix sum per index.'),
'R0024':('Copy the entire input into a new list. Find the first index of the minimum by updating the index only on strict decrease. Save the first value in a temporary variable, then exchange the two entries of the copy. Return the copy.',
         'Find the index of the first minimum. Build a fresh output from left to right. At position zero use the minimum, at the first minimum index use the original first value, elsewhere keep the original value.'),
'R0025':('Initialize both the running maximum and minimum to the first element. Traverse every element INCLUDING the first. Update both bounds, then append maximum minus minimum on each iteration. The first output is zero.',
         'For every endpoint recompute the minimum and maximum over indices zero through that endpoint inclusive. Append the difference between largest and smallest after the inner loop.'),
'R0026':('For each integer in order, append that integer to a fresh result list and then immediately append its arithmetic negative. Always append twice, including for zero. The result has twice the input length.',
         'Use a single loop with two separate insertions at the end of the result per iteration. First the unchanged number, then zero minus that number. Do not group numbers by sign.')}
def prompt(row,lang,hint,k):
    rid=row['id']
    assert rid in KEYS and row['part']=='train'
    p=REPAIR/'source/tasks'/(lang+'-'+row['task'])/'task.properties'
    sig=next(v.split('=',1)[1] for v in p.read_text(encoding='utf8').splitlines() if v.startswith('signature='))
    strategy=HINTS[rid][1 if k==1 else 0]
    if lang=='java':
        rules='Java. java.util.* already imported. Only the method, including braces. Use int variables, ArrayList<Integer> for the result, get, size, add, set, Math.min and Math.max, ordinary loops and conditionals. No streams, Collections or imports. No class. For numeric equality compare primitive ints.'
    else:
        rules='Python 3. Keep the given type annotations. Use simple loops, range, len, min, max, indexing, append and assignment only. No imports or helper functions. Indent the complete function body by four spaces.'
    task=f'{rules}\nImplement the following declaration exactly once:\n{sig}\nSpecification: {hint}\n{strategy}\nThe input is a nonempty list of integers. Indices start at zero. Do not modify the input. Explicitly return a NEW list of integers at the end, outside all loops.'
    if k==2:task+='\nRemember: '+row['rule']+'. Double-check the singleton case, duplicates and negative values before returning the function.'
    return [dict(role='system',content='Write exactly one fenced '+lang+' code block with the full function. No prose, no examples, no comments and no tests.'),dict(role='user',content=task)]
if __name__=='__main__':
    assert sys.argv[1:]==[REPAIR.name,'start','set1']
    assert teacher.read(REPAIR/'live.json')['ok']
    assert list(teacher.read(REPAIR/'set1.json')['chosen'])==KEYS
    teacher.prompt=prompt
    teacher.main()
