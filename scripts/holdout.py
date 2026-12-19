"""Synthetic evaluation only. Never imported by the application."""
from itertools import product
import json
import statistics
import time
from pathlib import Path
from translation import Translator

GROUPS = [
("tense and reference", "Maya Nora Leo Sami Rosa Nina Ben Lara Max Eva",
"""I had barely arrived when {} left.
By dawn, {} will have heard the news.
If {} had called, we would have stayed.
I thought {} was following us.
Nobody told {} where we had parked.
Why didn't {} wait for the signal?
We were about to leave without {}.
{} used to whistle on the way home.
What if {} hasn't reached the shore yet?
{} won't forgive me for this."""),
("tone and idiom","Mona Rami Salma Lina Omar Alex Tessa Adam Ryan Nadia",
"""Nice timing, {}. The bus just left.
Give me a break, {}.
{}, you're getting on my nerves.
I owe you one, {}.
{}, don't get cold feet now.
Please, {}, say something. Anything.
I'd give anything to hear {} laugh again.
I can't bring myself to tell {}.
{}, you scared me half to death!
Way to keep a secret, {}."""),
("location and negation","bakery|old mill|train station|back gate|clinic|tunnel|workshop|bridge|church|harbor",
"""Nobody made it past the {}.
Don't wait outside the {}.
We can't see the {} from down here.
I left a note just east of the {}.
The {} wasn't always this quiet.
Shouldn't we be heading toward the {}?
They'd already searched the {} twice.
Not a single light was on in the {}.
The {} is off limits until dawn.
I wish we'd never gone near the {}."""),
("inventory and objectives","wrench|key|battery|bandage|map|knife|flashlight|radio|pistol|rope",
"""Return the {} to its owner.
Hold E to inspect the {}.
Do not discard the last {}.
Search the shelves for a spare {}.
This {} is beyond repair.
Was that your {} or hers?
I traded the {} for two blankets.
Whoever took the {} left in a hurry.
We need the {}, not the box.
Hide the {} before they come back."""),
("quantities and notes","2 3 4 5 6 7 8 9 11 12",
"""Only {} rounds left in the magazine.
The convoy is {} hours overdue.
Keep at least {} meters between us.
I counted {} empty beds upstairs.
We need {} more signatures by Friday.
There are {} messages you haven't read.
Deliver {} bottles to the aid station.
We saved {} seats for the others.
{} people signed up. Nobody came.
The alarm goes off every {} minutes.""")]


def cases():
    for kind,subjects,lines in GROUPS:
        for phrase,value in product(lines.splitlines(),subjects.split("|") if "|" in subjects else subjects.split()):
            yield kind,phrase.format(value)


def run(output,model):
    rows=list(cases())
    assert len(set(s for k,s in rows))==len(rows)==500
    samples=[]
    with Path(output).open("x",encoding="utf8") as f:
        for i,(kind,text) in enumerate(rows):
            start=time.perf_counter()
            engine=Translator({},cpu=True)
            engine.model_name=model
            value=engine.translate(text)
            elapsed=round((time.perf_counter()-start)*1000,1)
            samples.append(elapsed)
            f.write(json.dumps(dict(index=i,kind=kind,source=text,arabic=value,ms=elapsed),ensure_ascii=False)+"\n")
            f.flush()
            print(i, text,"=>",value,elapsed,flush=True)
            if i%100==99:
                print(i+1,statistics.median(samples),flush=True)
            time.sleep(.06)


    print("MEDIAN",statistics.median(samples),"P95",sorted(samples)[474])


if __name__=="__main__":
    import sys
    run(sys.argv[1],sys.argv[2])
