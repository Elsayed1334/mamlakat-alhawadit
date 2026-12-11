import json, glob
STYLE=("Richly detailed children's picture-book illustration, hand-painted gouache texture, thick clean ink outlines, "
       "warm earthy palette of ochre, olive, terracotta and teal, busy detailed background, warm soft lighting. "
       "All human characters are Egyptian/Arab children and adults: warm wheatish-olive skin, dark brown or black hair, brown eyes, "
       "simple modest Egyptian clothing (cotton shirts, galabeya, headscarf where fitting). "
       "Warm friendly Middle-Eastern children's book style, NOT American cartoon: no blonde hair, no blue eyes, no pale skin. "
       "Subject and action in the lower two-thirds; the top third is simple sky, ceiling or plain wall with no faces. "
       "No text, no letters, no numbers, no speech bubbles, no captions anywhere.")
n=0
for f in sorted(glob.glob('/downloads/mamlakat/.gen/s*.json')):
    for s in json.load(open(f)):
        for i,pg in enumerate(s['pages'],1):
            open(f"/tmp/prompts/{s['id']}-{i}.txt","w").write(f"{STYLE}\nCharacters: {s['chars']}.\nScene: {pg['p']}.")
            n+=1
print("prompts",n)
