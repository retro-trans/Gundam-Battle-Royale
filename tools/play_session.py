"""Local input queue for muted PPSSPP playtests. Each lane has a separate memory stick."""
from headless import Core, BUTTONS, WORK
from build import TARGET
import time, os, sys

def play(run, lane):
    folder = WORK / "playtests" / run
    os.environ["GBR_PROFILE"] = str(folder / lane)
    queue = folder / (lane+".txt")
    seen = 0
    core = Core(TARGET)
    try:
        idle = time.monotonic()
        while time.monotonic()-idle<1200:
            steps = queue.read_text().splitlines()
            if len(steps)<=seen:
                time.sleep(.15)
                continue
            for step in steps[seen].split():
                if step=="quit":
                    return
                if step.isdigit():
                    core.run(int(step))
                elif step in ("logo","campaign"):
                    getattr(core,step)()
                elif step.startswith("@"):
                    core.shot("p15"+lane+step[1:])
                elif step.startswith(("save=","load=")):
                    core.state("p15"+lane+step[5:],step.startswith("save="))
                else:
                    keys,_,length = step.partition(":")
                    core.buttons.update(BUTTONS.index(k) for k in keys.split("+"))
                    core.run(int(length or 8))
                    core.buttons.clear()
                    core.run(8)
            seen+=1
            idle=time.monotonic()
            (folder/(lane+".progress")).write_text(str(seen))
    finally:
        core.close()

if __name__=="__main__":
    play(*sys.argv[1:])
