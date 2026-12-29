"""Local Japanese speech review queue. Source audio and transcripts stay in work/source."""
import os
import sys
import json
import io
import numpy as np
from archive import WORK, catalog, open_disc

base = WORK/"source"
sys.path.insert(0,str(base/"asr"))
for folder in (base/"gpu/nvidia").glob("*/bin"):
    os.environ["PATH"] = str(folder)+os.pathsep+os.environ["PATH"]
import av


def samples(data):
    with av.open(io.BytesIO(data)) as source:
        convert = av.AudioResampler(format="fltp",layout="mono",rate=16000)
        blocks = [frame.to_ndarray()[0] for packet in source.decode(audio=0)
                  for frame in convert.resample(packet)]
    return np.concatenate(blocks)


def transcribe(device,english=False):
    from faster_whisper import WhisperModel
    model = WhisperModel("small",device=device,compute_type="int8" if device=="cpu" else "float16",
                         cpu_threads=4,download_root=str(base/"models"),local_files_only=True)
    disc = open_disc()
    files,_ = catalog(disc)
    target = base/("drafts.jsonl" if english else "speech.jsonl")
    if not english and device=="cuda":
        target = base/"speech_gpu.jsonl"
    done = {json.loads(row)[0] for row in target.read_text("utf8").splitlines()} if target.exists() else set()
    names = [k for k in files if k.endswith(".at3") and k not in done]
    if target.name=="speech_gpu.jsonl":
        existing = {json.loads(row)[0] for row in (base/"speech.jsonl").read_text("utf8").splitlines()}
        names = [k for k in names if k not in existing]
    names.sort(key=lambda k:(not k.startswith(("vo","vpe_nmm","vpz_nmm")),k[8:],k))
    prompt = [model.hf_tokenizer.token_to_id(t) for t in
              ("<|startoftranscript|>","<|ja|>","<|translate|>" if english else "<|transcribe|>","<|notimestamps|>")]
    with target.open("a",encoding="utf8") as out:
        for i in range(0,len(names),8):
            batch = names[i:i+8]
            features = []
            for name in batch:
                _,p,l = files[name]
                wave = samples(disc[p:p+l])
                mel = model.feature_extractor(wave)
                features.append(mel[:,:max(500,len(wave)//160+120)])
            length = max(x.shape[1] for x in features)
            data = np.stack([np.pad(x,((0,0),(0,length-x.shape[1])),constant_values=x.min()) for x in features])
            encoded = model.encode(data)
            results = model.model.generate(encoded,[prompt]*len(batch),beam_size=2,max_length=44,no_repeat_ngram_size=3)
            for name,result in zip(batch,results):
                line = model.hf_tokenizer.decode(result.sequences_ids[0])
                print(json.dumps([name,line],ensure_ascii=False),file=out,flush=True)
            if i%80==0:
                print(i,batch[0],flush=True)


if __name__=="__main__":
    transcribe(sys.argv[1],"--english" in sys.argv)
