import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { LATER, LESSONS, lessonById, rowMoves, type Lesson, type LessonId } from './lessons';
import { preload } from './art';
import { isWide, sceneFit } from './fit';
import * as P from './progress';
import { fanfare, moveNote, ping, run, setSound } from './sound';
import { addPhoto } from './photos';
import { Makes } from './makes';
import { Beads, Burst, Choices, Icon, Panel, Pearl, PearlRain, Strip, Title } from './ui';

type Screen = 'home' | 'gather' | 'fresh' | 'learn' | 'real' | 'grow' | 'check' | 'yay' | 'makes';

const PACES = [
  { name: 'steady', ms: 1300 },
  { name: 'slow', ms: 2000 },
  { name: 'snail', ms: 3000 },
];

const SAYINGS = ['Boop received!', 'I’m going as fast as I can', 'Slow is a speed', 'Is that yarn for me?', 'I’m crocheted, you know', 'One more row? Please?'];

const THINGS = [
  { key: 'yarn', name: 'Chunky yarn', note: 'any colour' },
  { key: 'scissors', name: 'Scissors', note: 'any pair' },
  { key: 'needles', name: 'Needles', note: '5 mm' },
];

/** Swatches sway gently. The other pictures play one move and stop. */
const LOOPS = ['ridges', 'hole', 'wide', 'edge', 'pucker', 'smooth', 'bump'];

/** Pip's shell is full size by these lessons, so they get something else. */
const GIFTS: Partial<Record<LessonId, { name: string; text: string }>> = {
  off: { name: 'crown', text: 'Pip got a crown' },
  purl: { name: 'friend', text: 'Pip made a friend' },
};

const countLine = (l: Lesson, n: number) => `${n} of ${l.goal} ${l.goal === 1 ? l.one : l.many}`;

/** Keeps the phone from going to sleep while hands are busy. */
function useAwake(on: boolean) {
  useEffect(() => {
    if (!on || !('wakeLock' in navigator)) return;
    let lock: WakeLockSentinel | undefined;
    let over = false;
    const ask = async () => {
      if (document.visibilityState !== 'visible') return;
      try {
        const got = await navigator.wakeLock.request('screen');
        if (over) void got.release();
        else lock = got;
      } catch {
        // Low battery mode can refuse. Knitting still works.
      }
    };
    void ask();
    document.addEventListener('visibilitychange', ask);
    return () => {
      over = true;
      document.removeEventListener('visibilitychange', ask);
      void lock?.release();
    };
  }, [on]);
}

/** Fills the window with the scene, using the wide pictures when the window is wider than a phone. */
function useSceneFit(screen: Screen) {
  const ref = useRef<HTMLDivElement>(null);
  const [wide, setWide] = useState(() => isWide(innerWidth, innerHeight));
  useLayoutEffect(() => {
    const el = ref.current!;
    const fit = () => {
      const { clientWidth: w, clientHeight: h } = el;
      const f = sceneFit(w, h);
      el.style.setProperty('--fit', `translate(${f.x}px, ${f.y}px) scale(${f.s})`);
      setWide(isWide(w, h));
    };
    fit();
    const o = new ResizeObserver(fit);
    o.observe(el);
    return () => o.disconnect();
  }, [screen]);
  return { ref, wide };
}

export function App() {
  const [p, setP] = useState(P.load);
  const [screen, setScreen] = useState<Screen>('home');
  const [id, setId] = useState<LessonId>(() => P.currentLesson(P.load()));
  const [move, setMove] = useState(0);
  const [tick, setTick] = useState(0);
  const [tries, setTries] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [got, setGot] = useState<string[]>([]);
  const [open, setOpen] = useState(false);
  const [more, setMore] = useState(false);
  const [say, setSay] = useState('');
  const [pick, setPick] = useState(0);
  const [stage, setStage] = useState(() => P.shellStage(P.load()));
  const [photo, setPhoto] = useState<'none' | 'saving' | 'saved' | 'failed'>('none');
  const boops = useRef(0);
  const lastMove = useRef(-1);
  const sayTimer = useRef(0);
  const { ref: stageRef, wide } = useSceneFit(screen);
  useEffect(() => preload(wide), [wide]);
  const lesson = lessonById(id);
  const n = p.count[id];
  // The closing move waits until there is one stitch left, then it is the only one that matters.
  const last = !!lesson.ending && n === lesson.goal - 1;
  const row = rowMoves(lesson, n + 1);
  const moves = screen === 'real' ? row.moves : lesson.moves;
  const beat = moves.length - (lesson.ending ? 1 : 0);

  // Saved straight away, so closing the app right after a tap loses nothing.
  useLayoutEffect(() => P.save(p), [p]);
  useEffect(() => setSound(p.sound), [p.sound]);
  useAwake(screen === 'real');

  const go = useCallback((to: Screen) => {
    setScreen((from) => {
      // One step of browser history, so the phone's back button goes home instead of leaving.
      if (from === 'home' && to !== 'home') history.pushState({ pip: 1 }, '');
      return to;
    });
    setOpen(false);
    setMore(false);
    setSay('');
    setPlaying(to === 'real');
    setPhoto('none');
  }, []);

  useEffect(() => {
    const back = () => go('home');
    addEventListener('popstate', back);
    return () => removeEventListener('popstate', back);
  }, [go]);

  const home = () => {
    ping(659);
    if (history.state?.pip) history.back();
    else go('home');
  };

  // Leaving home settles Pip at the right size, even if the growing moment was skipped.
  useEffect(() => {
    if (screen !== 'grow') setStage(P.shellStage(p));
  }, [screen, p]);

  useEffect(() => {
    if (screen !== 'grow') return;
    const t = setTimeout(() => {
      setStage(P.shellStage(p));
      run(523, 659, 784, 1047);
    }, 650);
    return () => clearTimeout(t);
  }, [screen]);

  const show = (i: number) => {
    setMove(i);
    setTick((t) => t + 1);
    moveNote(i);
  };

  useEffect(() => {
    if (!playing || screen !== 'real') return;
    const t = setTimeout(() => show(last ? move : (move + 1) % beat), PACES[p.pace].ms);
    return () => clearTimeout(t);
  }, [playing, screen, move, tick, p.pace, id]);

  const speak = (text: string) => {
    clearTimeout(sayTimer.current);
    setSay(text);
    sayTimer.current = window.setTimeout(() => setSay(''), 2800);
  };
  const boop = () => {
    run(880, 1175);
    speak(SAYINGS[boops.current++ % SAYINGS.length]);
  };

  const startReal = () => {
    go('real');
    show(last ? beat : 0);
  };
  /** From practice to real yarn, by way of filling the needle if it's empty. */
  const nowForReal = () => {
    if (!lesson.freshNeedle || P.isStarted(p, id)) return startReal();
    run(523, 659);
    go('fresh');
  };
  const startLearn = () => {
    setMove(0);
    setTick((t) => t + 1);
    setTries(0);
    lastMove.current = 0;
    go('learn');
  };
  const begin = (which: LessonId) => {
    run(523, 784);
    setId(which);
    let next = p;
    if (P.isFull(p, which)) {
      if (!p.done[which]) {
        // They made them all, then closed the app before the check.
        setPick(0);
        return go('check');
      }
      next = P.restart(p, which);
      setP(next);
    }
    if (!next.gathered) return go('gather');
    if (P.isStarted(next, which)) {
      setMove(0);
      return startReal();
    }
    startLearn();
  };

  const tapMove = (i: number) => {
    show(i);
    if (screen !== 'learn') return;
    if (i === lesson.moves.length - 1 && lastMove.current === i - 1) {
      setTries((t) => {
        if (t === 2) setTimeout(() => run(784, 988, 1175, 1568), 350);
        return Math.min(3, t + 1);
      });
    }
    lastMove.current = i;
  };

  const toCheck = () => {
    setPick(0);
    run(659, 784);
    go('check');
  };
  const made = () => {
    const next = P.addOne(p, id);
    setP(next);
    if (P.shellStage(next) > P.shellStage(p)) go('grow');
    else if (P.isFull(next, id)) toCheck(); // a repeat, so there is nothing new for Pip
    else {
      run(784, 1047);
      if (lesson.ending && next.count[id] === lesson.goal - 1) {
        setMove(beat);
        setTick((t) => t + 1);
      }
      if (lesson.turnsWith) {
        // A new kind of row, so begin again from its first move.
        setMove(0);
        setTick((t) => t + 1);
      }
    }
  };
  const afterGrow = () => {
    if (P.isFull(p, id)) toCheck();
    else startReal();
  };
  const celebrate = () => {
    setP(P.finish(p, id));
    fanfare();
    go('yay');
  };
  const keepPhoto = async (e: Event) => {
    const input = e.currentTarget as HTMLInputElement;
    const file = input.files?.[0];
    input.value = '';
    if (!file) return;
    setPhoto('saving');
    try {
      await addPhoto(file, lesson.name);
      setPhoto('saved');
      run(1047, 1319);
    } catch {
      setPhoto('failed');
    }
  };
  const nextId = P.nextLesson(p, id);
  const next = nextId && lessonById(nextId);

  const pip = screen === 'home' || screen === 'grow' || screen === 'yay';
  const crown = stage >= P.CROWN_STAGE;
  /** Closed smiley eyes. The rest of the time Pip just blinks. */
  const happy = !!say || screen === 'grow' || screen === 'yay';
  const all = got.length === THINGS.length;
  const started = P.isStarted(p, id) && !(P.isFull(p, id) && p.done[id]);

  return (
    <main class={`stage on-${screen}`} ref={stageRef}>
      <div class="scene">
        {pip && (
          <>
            <Strip name="home" wide={wide} frames={12} />
            <Strip name={`shell${Math.min(stage, 10)}`} frames={12} at={[36, 258, 252, 294]} hidden={stage >= P.TOP_STAGE} />
            {stage >= P.FRIEND_STAGE && <Strip name="friend" frames={12} at={[222, 450, 168, 186]} />}
            {crown && <Strip name="crown" frames={12} at={[222, 288, 150, 120]} />}
            <div class={happy ? '' : 'blink'}>
              <Strip name="blink" frames={12} at={[222, 288, 150, 168]} />
            </div>
          </>
        )}
        {screen === 'gather' && <Strip name="gather" wide={wide} frames={8} />}
        {screen === 'fresh' && <Strip name="hug" wide={wide} frames={8} mode="once" />}
        {(screen === 'learn' || screen === 'real') && <Strip key={`${id}${move}-${tick}`} name={moves[move].key} wide={wide} frames={8} mode="once" />}
        {screen === 'check' && <Strip key={lesson.check[pick].strip} name={lesson.check[pick].strip} wide={wide} frames={8} mode={LOOPS.includes(lesson.check[pick].strip) ? 'loop' : 'once'} />}
        {screen === 'grow' && <Burst />}
        {pip && (
          <button class="boop" onClick={boop} aria-label="Boop Pip">
            <span />
          </button>
        )}
      </div>
      {screen === 'yay' && <PearlRain />}

      {screen === 'home' ? (
        <button class="icon left" onClick={() => (ping(784), go('makes'))} aria-label="Things you made">
          <Icon name="photos" />
        </button>
      ) : (
        <button class="icon left" onClick={home} aria-label="Back to Pip">
          <Icon name="back" />
        </button>
      )}
      <button class="icon right" onClick={() => setP({ ...p, sound: !p.sound })} aria-label={p.sound ? 'Turn sound off' : 'Turn sound on'}>
        <Icon name={p.sound ? 'sound' : 'mute'} />
      </button>

      {pip && (
        <div class={`bubble${say ? ' show' : ''}`} role="status">
          {say}
        </div>
      )}

      {screen === 'home' && (
        <div class="ui">
          <Title name="home" text="Knit Pip a bigger shell" sub="It only grows when you knit in real life." />
          <Panel>
            <div class="row">
              <button class="lesson-name" aria-expanded={open} onClick={() => (ping(988), setOpen(!open))}>
                {lesson.name}
                <span class={open ? 'flip' : ''}>
                  <Icon name="up" />
                </span>
              </button>
              <span>{countLine(lesson, n)}</span>
            </div>
            {open && (
              <div class="lessons">
                {LESSONS.map((l, i) => (
                  <button
                    key={l.id}
                    onClick={() => {
                      if (P.isOpen(p, l.id)) {
                        ping(988);
                        setId(l.id);
                        setOpen(false);
                      } else {
                        ping(330);
                        speak('One lesson at a time');
                      }
                    }}
                  >
                    <Pearl full={p.done[l.id]} colour={i} />
                    {l.name}
                  </button>
                ))}
                {LATER.map((t) => (
                  <span key={t}>
                    <Pearl full={false} />
                    <span>
                      {t}
                      <small>coming later</small>
                    </span>
                  </span>
                ))}
              </div>
            )}
            {!open && lesson.goal > 1 && <Beads n={n} of={lesson.goal} label={countLine(lesson, n)} />}
            <button class="main" onClick={() => begin(id)}>
              {started ? 'Keep going' : p.done[id] ? 'Do it again' : 'Let’s go'}
            </button>
          </Panel>
        </div>
      )}

      {screen === 'gather' && (
        <div class="ui">
          <Title name="gather" text="Find these for real" sub="Tap each one once it’s in your hands." />
          <Panel>
            <div class="choices things" role="group" aria-label="What you need">
              {THINGS.map((t) => {
                const on = got.includes(t.key);
                return (
                  <button
                    key={t.key}
                    aria-pressed={on}
                    onClick={() => {
                      on ? ping(440) : run(784, 1047);
                      setGot(on ? got.filter((k) => k !== t.key) : [...got, t.key]);
                    }}
                  >
                    <span class="spot">
                      <Pearl full={on} big={on} />
                    </span>
                    {t.name}
                    <small>{on ? 'got it' : t.note}</small>
                  </button>
                );
              })}
            </div>
            <button
              class={all ? 'main' : 'main soft'}
              onClick={() => {
                if (!all) return ping(330);
                run(523, 659, 784);
                setP({ ...p, gathered: true });
                startLearn();
              }}
            >
              {all ? 'Show me how' : 'Still looking'}
            </button>
          </Panel>
        </div>
      )}

      {screen === 'fresh' && (
        <div class="ui">
          <Title name="fresh" text="Fill your needle" sub="This one starts a brand new piece." />
          <Panel>
            <div class="row">
              <b class="where">Cast on 12 stitches</b>
            </div>
            <div class="tip">
              Tie a slip knot, then add 11 more loops, like last time. Pip will wait.
            </div>
            <button
              class="main soft"
              onClick={() => {
                setId('cast');
                begin('cast');
              }}
            >
              Remind me how
            </button>
            <button class="main" onClick={startReal}>
              They’re on
            </button>
          </Panel>
        </div>
      )}

      {(screen === 'learn' || screen === 'real') && (
        <div class="ui">
          <Title word name={`w_${moves[move].word ?? moves[move].key}`} text={moves[move].label} sub={moves[move].how} />
          <Panel>
            <div class="row">
              <b class="where" aria-live="polite">
                {screen === 'learn' ? `Practice ${tries} of 3` : lesson.turnsWith ? `Row ${n + 1}: ${row.name === 'knit' ? 'knit this one' : 'purl this one'}` : countLine(lesson, n)}
              </b>
              {screen === 'learn' ? (
                tries < 3 && (
                  <button class="link" onClick={nowForReal} aria-label="Skip, I know this">
                    Skip
                  </button>
                )
              ) : (
                <button class="link" aria-expanded={more} onClick={() => (ping(880), setMore(!more))}>
                  {more ? 'Close' : 'Options'}
                </button>
              )}
            </div>
            {more && screen === 'real' ? (
              <div class="options">
                <button class="small" onClick={() => setPlaying(!playing)}>
                  {playing ? 'Pause' : 'Play'}
                </button>
                <button class="small" onClick={() => (ping(880), setP({ ...p, pace: (p.pace + 1) % 3 }))} aria-label={`Speed: ${PACES[p.pace].name}`}>
                  {PACES[p.pace].name}
                </button>
                <button
                  class="small"
                  disabled={n <= lesson.start}
                  onClick={() => {
                    ping(392);
                    setP(P.takeOne(p, id));
                    if (last || lesson.turnsWith) setMove(0);
                  }}
                  aria-label={`Take one ${lesson.one} off the count`}
                >
                  Undo
                </button>
              </div>
            ) : (
              <Choices label="The moves" items={moves.map((m) => m.label)} value={move} pick={tapMove} />
            )}
            {screen === 'real' ? (
              <button class="main" onClick={made}>
                {last ? 'All done' : lesson.doneButton}
              </button>
            ) : tries < 3 ? (
              <button class="main soft" onClick={() => tapMove((move + 1) % moves.length)}>
                {`Next: ${moves[(move + 1) % moves.length].label.toLowerCase()}`}
              </button>
            ) : (
              <button class="main" onClick={nowForReal}>
                Now for real
              </button>
            )}
          </Panel>
        </div>
      )}

      {screen === 'grow' && (
        <div class="ui">
          <Title {...(GIFTS[id] ?? { name: 'grow', text: 'Pip grew a little' })} sub={`${countLine(lesson, n)}, by your own hands.`} />
          <Panel>
            <Beads n={n} of={lesson.goal} label={countLine(lesson, n)} />
            <button class="main" onClick={afterGrow}>
              {P.isFull(p, id) ? 'Check mine' : `On to ${lesson.one} ${n + 1}`}
            </button>
          </Panel>
        </div>
      )}

      {screen === 'check' && (
        <div class="ui">
          <Title name="check" text="Hold yours up to this" sub="Which one sounds most like it?" />
          <Panel>
            <div class="row">
              <b class="where">{lesson.check[pick].heading}</b>
            </div>
            <Choices label="What yours looks like" items={lesson.check.map((c) => c.label)} value={pick} pick={(i) => (ping([784, 587, 659][i]), setPick(i))} />
            <div class="tip" aria-live="polite">
              {lesson.check[pick].tip}
            </div>
            <button class="main" onClick={celebrate}>
              {lesson.check[pick].ok ? 'Mine’s like that' : 'Fixed it'}
            </button>
          </Panel>
        </div>
      )}

      {screen === 'yay' && (
        <div class="ui">
          <Title name={lesson.yayTitle} text={{ slip: 'You tied a slip knot', cast: 'Twelve little stitches', knit: 'You really knitted that', off: 'You made a real thing', purl: 'Smooth as satin' }[id]} sub={lesson.yayLine} />
          <Panel>
            <label class="main soft">
              {{ none: 'Keep a photo of it', saving: 'Saving…', saved: 'Saved! Add another?', failed: 'That didn’t save. Try again?' }[photo]}
              <input type="file" accept="image/*" onChange={keepPhoto} />
            </label>
            <button
              class="main"
              onClick={() => {
                if (next) begin(next.id);
                else {
                  setId(P.currentLesson(p));
                  home();
                }
              }}
            >
              {next ? `Next: ${next.name.toLowerCase()}` : 'Back to Pip'}
            </button>
          </Panel>
        </div>
      )}

      {screen === 'makes' && <Makes />}
    </main>
  );
}
