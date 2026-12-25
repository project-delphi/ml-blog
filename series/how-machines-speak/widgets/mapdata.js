// mapdata.js: the dated map on the landing page of "How Machines Learn to Speak", as data.
//
// Every milestone answers the series' standing question in two halves: what does the system
// predict, and how does that become sound? Each one names its kind:
//   invented   a working system is shown, before or apart from the paper that others cite
//   published  a paper that others built on
//   adopted    a product, or a public release that people could use
// and each links to the part whose experiment shows the idea. `when` is a decimal year, used
// only to place the mark; `date` is what the source says. `cite` is the key of the source in
// references.bib, which the table on the page cites. check_map.mjs keeps the two in step.

export const FROM = 1975;
export const TO = 2027;

export const LANES = [
  { id: "rules", name: "Rules and resonances", gist: "People write the rules. Nothing is learned." },
  { id: "joined", name: "Joined recordings", gist: "The sound is cut from a recorded voice and joined." },
  { id: "stats", name: "Statistics of speech features", gist: "A model predicts features. A fixed formula makes the wave." },
  { id: "neural", name: "Networks that predict frames or samples", gist: "A network predicts the picture of the sound, or the wave itself." },
  { id: "codes", name: "Codes and language models", gist: "Sound becomes whole numbers, and a language model predicts them." },
  { id: "noise", name: "From noise to speech", gist: "A network moves random numbers, step by step, towards speech." },
];

export const KINDS = {
  invented: "a working system is shown",
  published: "published",
  adopted: "adopted: a product or a public release",
};

export const PARTS = {
  4: { slug: "how-machines-speak-before-deep-learning", lab: "build a word from recorded pieces" },
  5: { slug: "how-machines-speak-wavenet-tacotron-fastspeech", lab: "give three sounds a number of frames each" },
  6: { slug: "how-machines-speak-many-correct-outputs", lab: "hear what an average of right answers costs" },
  7: { slug: "how-machines-speak-speech-as-language", lab: "turn a point into codes and predict the next one" },
  8: { slug: "how-machines-speak-noise-to-speech", lab: "move 300 noise points towards a right answer" },
  10: { slug: "how-machines-speak-laptop-or-gpu", lab: "pay for a month of speech three ways" },
  11: { slug: "how-machines-speak-where-useful", lab: "filter six options by your own constraints" },
};

export const MILESTONES = [
  { id: "mitalk", when: 1979.5, date: "1979", name: "MITalk-79 is demonstrated", kind: "invented", lane: "rules", part: 4, cite: "klatt1987",
    predicts: "Nothing is learned. Rules written by hand turn text into sounds, and give each sound a length and a pitch.",
    sound: "The rules set the controls of a synthesiser built from resonators, and the synthesiser makes the wave." },
  { id: "klatt", when: 1980.3, date: "1980", name: "Klatt's formant synthesiser", kind: "published", lane: "rules", part: 4, cite: "klatt1980",
    predicts: "Nothing is predicted. Thirty-nine control values, about twenty of them changing, are set every 5 ms: resonances, their widths, loudness and pitch.",
    sound: "Digital resonators filter a buzz or a hiss into a wave of 10,000 samples a second." },
  { id: "dectalk", when: 1983.5, date: "1983", name: "DECtalk is announced", kind: "adopted", lane: "rules", part: 4, cite: "klatt1987",
    predicts: "The same rules as Klatt's research system, licensed to a computer maker.",
    sound: "The same resonators, in a box that could be bought." },
  { id: "nvda", when: 2026.3, date: "2026", name: "A screen reader still ships a rule-based voice", kind: "adopted", lane: "rules", part: 11, cite: "nvda_userguide",
    predicts: "Still nothing learned: the NVDA screen reader bundles eSpeak NG, whose voices are made by rules.",
    sound: "The program computes the wave itself: about 15 ms for a short sentence on this series' laptop." },
  { id: "psola", when: 1989.7, date: "1989", name: "PSOLA joins recorded diphones", kind: "published", lane: "joined", part: 4, cite: "charpentier1989",
    predicts: "Nothing about the wave. Recorded pieces that run from the middle of one sound to the middle of the next are looked up.",
    sound: "The pieces are overlapped and added, one pitch period at a time, which also changes their pitch and length." },
  { id: "chatr", when: 1994.6, date: "1994", name: "CHATR, a general system that can join recorded units", kind: "invented", lane: "joined", part: 4, cite: "black1994chatr",
    predicts: "A pitch target and a length for every sound, from rules.",
    sound: "One of its several back ends joins recorded pieces picked from a database. The search with two costs was written down in 1996." },
  { id: "huntblack", when: 1996.4, date: "1996", name: "Hunt and Black write the search down", kind: "published", lane: "joined", part: 4, cite: "hunt1996",
    predicts: "The same targets, with two costs: how far a piece is from its target, and how badly it joins its neighbour.",
    sound: "Dynamic programming finds the cheapest path through the recorded pieces, and the pieces are joined." },
  { id: "siri", when: 2017.6, date: "August 2017", name: "Apple describes Siri's voice", kind: "adopted", lane: "joined", part: 4, cite: "apple2017siri",
    predicts: "A deep network scores the candidate pieces. The pieces are still recordings.",
    sound: "The chosen half-sounds are joined, as in 1996." },
  { id: "hmm", when: 1999.7, date: "1999", name: "Hidden Markov models for spectrum, pitch and length", kind: "published", lane: "stats", part: 4, cite: "yoshimura1999",
    predicts: "For each sound in its context: the shape of its spectrum, its pitch, and how long each state lasts.",
    sound: "The predictions are smoothed, and a vocoder, a fixed formula, turns them into a wave." },
  { id: "hts", when: 2002.9, date: "December 2002", name: "The HTS toolkit is released", kind: "adopted", lane: "stats", part: 4, cite: "zen2007hts",
    predicts: "The same hidden Markov models, as open tools that anyone could train.",
    sound: "The same vocoder as in 1999 turns the predictions into a wave." },
  { id: "dnn", when: 2013.4, date: "2013", name: "A neural network predicts the vocoder's settings", kind: "published", lane: "stats", part: 4, cite: "zen2013",
    predicts: "A feed-forward network maps the text features of each 5 ms frame to vocoder settings.",
    sound: "The same smoothing and the same vocoder as before. Only the predictor changed." },
  { id: "wavenet", when: 2016.7, date: "September 2016", name: "WaveNet", kind: "invented", lane: "neural", part: 5, cite: "oord2016wavenet",
    predicts: "A probability for each of 256 levels of the next sample, given the samples so far and features of the text.",
    sound: "One level is drawn, appended, and the network runs again: the samples are the sound." },
  { id: "assistant", when: 2017.76, date: "October 2017", name: "WaveNet speaks in a phone assistant", kind: "adopted", lane: "neural", part: 5, cite: "deepmind2017assistant",
    predicts: "A second network, trained to copy the first, gives every sample at once.",
    sound: "No loop over samples: its makers report 50 ms of work for a second of speech." },
  { id: "tacotron2", when: 2017.96, date: "December 2017", name: "Tacotron 2", kind: "published", lane: "neural", part: 5, cite: "shen2018tacotron2",
    predicts: "Mel-spectrogram frames, one after another, from letters. Attention decides which letter each frame reads.",
    sound: "A WaveNet turns the frames into samples." },
  { id: "fastspeech", when: 2019.4, date: "May 2019", name: "FastSpeech", kind: "published", lane: "neural", part: 5, cite: "ren2019fastspeech",
    predicts: "A number of frames for every sound, and then all the frames at once.",
    sound: "A separate vocoder turns the frames into samples." },
  { id: "hifigan", when: 2020.8, date: "October 2020", name: "HiFi-GAN", kind: "published", lane: "neural", part: 5, cite: "kong2020hifigan",
    predicts: "A vocoder only: the wave, from a mel spectrogram, trained against networks that judge whether it sounds real.",
    sound: "Its output is the wave, at 22,050 samples a second." },
  { id: "vits", when: 2021.45, date: "June 2021", name: "VITS", kind: "published", lane: "neural", part: 6, cite: "kim2021vits",
    predicts: "One model from text to wave. A hidden variable is drawn at random, so one text can come out in many ways.",
    sound: "A decoder inside the same model turns the hidden variable into the wave." },
  { id: "kokoro", when: 2024.98, date: "December 2024", name: "Kokoro-82M is published", kind: "adopted", lane: "neural", part: 10, cite: "kokoro_card",
    predicts: "An open model of 82 million parameters, built on a design that predicts a length, a pitch and a loudness for the sounds.",
    sound: "Its decoder makes the wave directly, faster than speech on a laptop." },
  { id: "soundstream", when: 2021.52, date: "July 2021", name: "SoundStream", kind: "published", lane: "codes", part: 7, cite: "zeghidour2022soundstream",
    predicts: "Not speech from text. An encoder turns any audio into a short list of whole numbers, called codes.",
    sound: "A decoder rebuilds the wave from the codes. Later systems predict these codes." },
  { id: "valle", when: 2023.02, date: "January 2023", name: "VALL-E", kind: "published", lane: "codes", part: 7, cite: "wang2023valle",
    predicts: "A codec's codes, in the way a language model predicts words, from the sounds of the text and three seconds of a voice.",
    sound: "The codec's decoder turns the codes into the wave." },
  { id: "qwen", when: 2026.06, date: "January 2026", name: "Qwen3-TTS, with open weights", kind: "adopted", lane: "codes", part: 7, cite: "hu2026qwen3tts",
    predicts: "A language model predicts speech codes: 12.5 steps a second, 16 codes at each step.",
    sound: "A small network decodes the codes into audio." },
  { id: "gradtts", when: 2021.37, date: "May 2021", name: "Grad-TTS", kind: "published", lane: "noise", part: 8, cite: "popov2021gradtts",
    predicts: "A direction in which to move a noisy mel spectrogram, so that many small moves turn noise into speech.",
    sound: "A vocoder turns the finished spectrogram into the wave." },
  { id: "voicebox", when: 2023.48, date: "June 2023", name: "Voicebox", kind: "published", lane: "noise", part: 8, cite: "le2023voicebox",
    predicts: "A velocity that fills in a missing stretch of mel spectrogram, given the text and the audio around it.",
    sound: "A HiFi-GAN vocoder turns the spectrogram into the wave." },
  { id: "f5", when: 2024.77, date: "October 2024", name: "F5-TTS", kind: "published", lane: "noise", part: 8, cite: "chen2024f5tts",
    predicts: "A velocity from noise to a mel spectrogram, with no separate model of how long each sound lasts.",
    sound: "A vocoder turns the spectrogram into the wave." },
];

// Milestones in the order of their dates.
export const byDate = () => [...MILESTONES].sort((a, b) => a.when - b.when);
// The stretch of years a lane covers on this map: its first milestone to its last.
export const span = (lane) => {
  const w = MILESTONES.filter((m) => m.lane === lane).map((m) => m.when);
  return [Math.min(...w), Math.max(...w)];
};
// Lanes that have a milestone in a given year: the eras overlap.
export const lanesAt = (year) => LANES.filter((l) => span(l.id)[0] <= year && year <= span(l.id)[1]).map((l) => l.id);
export const linkOf = (m, base = "../../posts/") => `${base}${PARTS[m.part].slug}/`;
