import React from "react";
import { interpolate, random, spring } from "remotion";

export const INK = "#1B1420", CREAM = "#FFF1D6", YEL = "#FFD23F", ORA = "#FF6B2C", TEA = "#12B5A6", PIN = "#FF4F7B", VIO = "#2B1B4D";
export const FONT = "Lalezar";
const L = { stroke: INK, strokeWidth: 12, strokeLinejoin: "round", strokeLinecap: "round" };
export const sp = (f, delay = 0, damping = 11) => spring({ frame: f - delay, fps: 30, config: { damping, stiffness: 150, mass: 0.7 } });
const lerp = (f, a, b, c, d) => interpolate(f, [a, b], [c, d], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

const Txt = ({ x, y, size, fill = INK, children, ...rest }) => (
  <text x={x} y={y} fontSize={size} fill={fill} fontFamily={FONT} textAnchor="middle" direction="rtl" {...rest}>{children}</text>
);

const Rays = ({ f, fill, opacity = 0.14, cy = 900 }) => (
  <g transform={`translate(540 ${cy}) rotate(${f * 0.5})`} fill={fill} opacity={opacity}>
    {Array.from({ length: 12 }, (_, i) => (
      <path key={i} d="M0 0 L-150 -1500 L150 -1500 Z" transform={`rotate(${i * 30})`} />
    ))}
  </g>
);

const Mascot = ({ x, y, s = 1, f, mood = "happy", c = TEA, left = [-205, 70], right = [205, 70], walk = false, look = [0, 0], legs = true }) => {
  const b = Math.sin(f / 4) * 6;
  const w = walk ? Math.sin(f / 2.4) * 34 : 0;
  const blink = f % 64 < 4;
  const shut = mood === "sleep" || (blink && mood !== "shock");
  const er = mood === "shock" ? 34 : 27;
  const ring = mood === "shock" ? Math.sin(f * 1.7) * 6 : 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {legs && <g fill="none" {...L} strokeWidth={20}>
        <path d={`M-50 130 L${-55 + w} 212 l-34 0`} />
        <path d={`M50 130 L${55 - w} 212 l34 0`} />
      </g>}
      <g transform={`translate(0 ${b}) rotate(${ring})`}>
        <circle cx={-82} cy={-128} r={46} fill={YEL} {...L} />
        <circle cx={82} cy={-128} r={46} fill={YEL} {...L} />
        <path d="M0 -150 L0 -176 M-26 -178 L26 -178" fill="none" {...L} strokeWidth={18} />
        <circle r={148} fill={c} {...L} />
        <circle r={112} fill={CREAM} {...L} strokeWidth={8} />
        {Array.from({ length: 12 }, (_, i) => (
          <path key={i} d="M0 -100 L0 -88" stroke={INK} strokeWidth={6} strokeLinecap="round" transform={`rotate(${i * 30})`} />
        ))}
        {[-40, 40].map((ex) => shut ? (
          <path key={ex} d={`M${ex - 22} -22 q22 18 44 0`} fill="none" {...L} strokeWidth={8} />
        ) : (
          <g key={ex}>
            <circle cx={ex} cy={-24} r={er} fill="#fff" {...L} strokeWidth={7} />
            <circle cx={ex + look[0]} cy={-24 + look[1]} r={mood === "shock" ? 9 : 13} fill={INK} />
            {(mood === "zombie" || mood === "tired") && <path d={`M${ex - 30} -26 a30 30 0 0 1 60 0 Z`} fill={c} stroke={INK} strokeWidth={7} strokeLinejoin="round" />}
          </g>
        ))}
        {mood === "happy" && <path d="M-34 28 Q0 74 34 28 Z" fill={PIN} {...L} strokeWidth={8} />}
        {mood === "shock" && <ellipse cy={50} rx={20} ry={28} fill={INK} />}
        {mood === "zombie" && <path d="M-30 48 q10 -14 20 0 t20 0 t20 0" fill="none" {...L} strokeWidth={8} />}
        {mood === "tired" && <path d="M-26 56 Q0 34 26 56" fill="none" {...L} strokeWidth={8} />}
        {mood === "sleep" && <ellipse cy={44} rx={14} ry={10 + Math.sin(f / 7) * 6} fill={INK} />}
        <path d={`M-142 24 Q-196 40 ${left[0]} ${left[1]}`} fill="none" {...L} strokeWidth={20} />
        <path d={`M142 24 Q196 40 ${right[0]} ${right[1]}`} fill="none" {...L} strokeWidth={20} />
      </g>
    </g>
  );
};

const Phone = ({ x, y, s = 1, rot = 0, f, id, speed = 15, face = false, legs = false }) => {
  const cols = [PIN, TEA, YEL, ORA];
  const off = f * speed;
  const first = Math.floor(off / 190);
  const w = Math.sin(f / 2) * 24;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      {legs && <path d={`M-40 215 L${-40 + w} 290 l-28 0 M40 215 L${40 - w} 290 l-28 0`} fill="none" {...L} strokeWidth={16} />}
      <clipPath id={id}><rect x={-98} y={-190} width={196} height={380} rx={16} /></clipPath>
      <rect x={-118} y={-222} width={236} height={444} rx={36} fill={INK} />
      <rect x={-98} y={-190} width={196} height={380} rx={16} fill={CREAM} />
      <g clipPath={`url(#${id})`}>
        {[0, 1, 2, 3].map((k) => {
          const n = first + k;
          const yy = -190 + n * 190 - off;
          return (
            <g key={n} transform={`translate(0 ${yy})`}>
              <rect x={-84} y={12} width={168} height={118} rx={12} fill={cols[n % 4]} />
              <path d="M-14 46 L24 71 L-14 96 Z" fill={CREAM} />
              <rect x={-84} y={142} width={110} height={12} rx={6} fill={INK} opacity={0.35} />
              <rect x={-84} y={162} width={70} height={12} rx={6} fill={INK} opacity={0.2} />
            </g>
          );
        })}
      </g>
      {face && <g>
        <rect x={-80} y={-80} width={160} height={150} rx={30} fill={CREAM} {...L} strokeWidth={8} />
        <circle cx={-30} cy={-24} r={12} fill={INK} /><circle cx={30} cy={-24} r={12} fill={INK} />
        <path d="M-26 34 Q0 8 26 34" fill="none" {...L} strokeWidth={8} />
      </g>}
    </g>
  );
};

const Heart = ({ x, y, s, fill, o }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} opacity={o} d="M0 34 C-60 -8 -38 -52 0 -22 C38 -52 60 -8 0 34 Z" fill={fill} {...L} strokeWidth={9} />
);

const Scroll = ({ f }) => {
  const a = sp(f, 0), b = sp(f, 4);
  return (
    <g>
      <Rays f={f} fill={YEL} opacity={0.35} />
      {Array.from({ length: 9 }, (_, i) => {
        const life = (f * 1.1 + i * 9) % 78;
        return <Heart key={i} x={770 + (random(`h${i}`) - 0.5) * 260 + Math.sin(life / 8 + i) * 26} y={760 - life * 8} s={0.8 + random(`s${i}`) * 0.7} fill={i % 2 ? PIN : CREAM} o={lerp(life, 55, 78, 1, 0)} />;
      })}
      <ellipse cx={540} cy={1296} rx={400} ry={34} fill={INK} opacity={0.18} />
      <Mascot x={375} y={lerp(a, 0, 1, 1500, 960)} s={1.5} f={f} mood="zombie" look={[12, 6]} left={[-190, 110]} right={[190, 40]} />
      <Phone x={lerp(b, 0, 1, 1400, 765)} y={960 + Math.sin(f / 6) * 10} s={1.35} rot={7 + Math.sin(f / 9) * 3} f={f} id="ph1" speed={26} />
    </g>
  );
};

const Hour = ({ f }) => {
  const s = sp(f, 2), sweep = lerp(f, 10, 34, 0, 120);
  const r = 285, a = (sweep - 90) * Math.PI / 180;
  return (
    <g>
      <Rays f={f} fill={ORA} />
      <g transform={`translate(540 935) scale(${s})`}>
        <circle r={350} fill={PIN} {...L} strokeWidth={16} />
        <circle r={300} fill="#fff" {...L} />
        {sweep > 0 && <path d={`M0 0 L0 ${-r} A${r} ${r} 0 0 1 ${r * Math.cos(a)} ${r * Math.sin(a)} Z`} fill={ORA} />}
        {Array.from({ length: 12 }, (_, i) => <path key={i} d={i % 3 ? "M0 -282 L0 -254" : "M0 -282 L0 -232"} stroke={INK} strokeWidth={i % 3 ? 10 : 18} strokeLinecap="round" transform={`rotate(${i * 30})`} />)}
        <path d="M0 26 L0 -160" stroke={INK} strokeWidth={26} strokeLinecap="round" transform={`rotate(${sweep})`} />
        <path d="M0 40 L0 -226" stroke={INK} strokeWidth={14} strokeLinecap="round" transform={`rotate(${sweep * 12})`} />
        <circle r={24} fill={YEL} {...L} />
      </g>
      <Phone x={850} y={1190} s={0.72 * sp(f, 14)} rot={14 + Math.sin(f / 3) * 5} f={f} id="ph2" speed={30} />
    </g>
  );
};

const MONTHS = ["كانون 2", "شباط", "آذار", "نيسان", "أيار", "حزيران", "تموز", "آب", "أيلول", "تشرين 1", "تشرين 2", "كانون 1"];
const Calendar = ({ f }) => (
  <g>
    <Rays f={f} fill={CREAM} opacity={0.16} />
    {MONTHS.map((m, i) => {
      const x = 852 - (i % 3) * 312, y = 610 + Math.floor(i / 3) * 192;
      const s = sp(f, i * 0.9);
      const hit = i < 2 ? lerp(f, 18 + i * 9, 22 + i * 9, 0, 1) : 0;
      const shake = hit > 0 && f < 32 + i * 9 ? Math.sin(f * 2.4) * 6 : 0;
      return (
        <g key={m} transform={`translate(${x} ${y}) scale(${s}) rotate(${shake})`}>
          <rect x={-140} y={-80} width={280} height={164} rx={22} fill={hit ? PIN : CREAM} {...L} />
          <path d="M-140 -36 L-140 -58 a22 22 0 0 1 22 -22 L118 -80 a22 22 0 0 1 22 22 L140 -36 Z" fill={hit ? INK : ORA} {...L} />
          <Txt x={0} y={42} size={64} fill={hit ? CREAM : INK}>{m}</Txt>
          {hit > 0 && <g transform={`scale(${3 - 2 * hit})`} opacity={hit}><path d="M-104 -52 L104 58 M104 -52 L-104 58" fill="none" stroke={YEL} strokeWidth={20} strokeLinecap="round" /></g>}
        </g>
      );
    })}
  </g>
);

const Hourglass = ({ f, d }) => {
  const p = lerp(f, 4, Math.max(20, d - 8), 0.08, 0.95), s = sp(f, 0);
  const top = -235 * (1 - p), hw = 190 * (1 - p), pile = 210 * p;
  return (
    <g>
      <Rays f={f} fill={YEL} opacity={0.22} />
      <g transform={`translate(420 940) scale(${s}) rotate(${Math.sin(f / 7) * 3})`}>
        <path d="M-205 -290 C-205 -110 -26 -60 -26 0 C-26 60 -205 110 -205 290 L205 290 C205 110 26 60 26 0 C26 -60 205 -110 205 -290 Z" fill="#fff" {...L} strokeWidth={16} />
        <path d={`M${-hw} ${top} L${hw} ${top} Q${hw * 0.6} ${top * 0.35} 0 0 Q${-hw * 0.6} ${top * 0.35} ${-hw} ${top} Z`} fill={ORA} />
        <path d="M0 -10 L0 280" stroke={ORA} strokeWidth={14} strokeDasharray="26 12" strokeDashoffset={-f * 16} />
        <path d={`M-188 282 Q-150 ${282 - pile * 0.5} 0 ${282 - pile} Q150 ${282 - pile * 0.5} 188 282 Z`} fill={ORA} />
        <rect x={-250} y={-340} width={500} height={56} rx={24} fill={VIO} {...L} />
        <rect x={-250} y={284} width={500} height={56} rx={24} fill={VIO} {...L} />
      </g>
      <Mascot x={840} y={1080 - Math.abs(Math.sin(f / 5)) * 26} s={0.98 * sp(f, 8)} f={f} mood="shock" look={[-10, -4]} left={[-120, -150]} right={[120, -150]} />
    </g>
  );
};

const DayNight = ({ f }) => {
  const ang = f * 9, day = (Math.cos(ang * Math.PI / 180) + 1) / 2;
  return (
    <g>
      <rect width={1080} height={1920} fill={VIO} />
      <rect width={1080} height={1920} fill="#FF9A4D" opacity={day} />
      {Array.from({ length: 26 }, (_, i) => <circle key={i} cx={random(`x${i}`) * 1080} cy={random(`y${i}`) * 1000} r={3 + random(`r${i}`) * 5} fill={CREAM} opacity={(1 - day) * (0.5 + 0.5 * Math.sin(f / 3 + i))} />)}
      <g transform={`rotate(${ang} 540 1200)`}>
        <g transform="translate(540 580)">
          <circle r={104} fill={YEL} {...L} />
          {Array.from({ length: 10 }, (_, i) => <path key={i} d="M0 -134 L0 -168" {...L} stroke={YEL} strokeWidth={20} transform={`rotate(${i * 36})`} />)}
        </g>
        <path transform="translate(540 1820)" d="M40 -110 A112 112 0 1 0 104 52 A92 92 0 0 1 40 -110 Z" fill={CREAM} {...L} />
      </g>
      <path d="M0 1230 Q540 1130 1080 1230 L1080 1920 L0 1920 Z" fill={TEA} {...L} />
      <Mascot x={490} y={940} s={1.3} f={f} mood="tired" c={PIN} walk look={[12, 8]} right={[215, 30]} left={[-190, 110]} />
      <Phone x={800} y={950 + Math.sin(f / 4) * 8} s={0.72} rot={10} f={f} id="ph3" speed={30} />
    </g>
  );
};

const Books = ({ f }) => {
  const cols = [PIN, TEA, ORA, VIO, CREAM], n = 9, land = 6 + n * 3;
  const jump = f > land + 8 ? Math.abs(Math.sin((f - land) / 5)) * 34 : 0;
  return (
    <g>
      <Rays f={f} fill={ORA} opacity={0.2} />
      <ellipse cx={540} cy={1306} rx={360} ry={30} fill={INK} opacity={0.18} />
      {Array.from({ length: n }, (_, i) => {
        const s = sp(f, 3 + i * 3, 13), w = 440 + random(`w${i}`) * 130, x = 540 + (random(`bx${i}`) - 0.5) * 70, y = 1270 - i * 56;
        return (
          <g key={i} transform={`translate(${x} ${lerp(s, 0, 1, -200, y)})`}>
            <rect x={-w / 2} y={-28} width={w} height={56} rx={12} fill={cols[i % 5]} {...L} strokeWidth={10} />
            <path d={`M${-w / 2 + 44} -24 L${-w / 2 + 44} 24 M${-w / 2 + 70} -24 L${-w / 2 + 70} 24`} stroke={i % 5 === 3 ? CREAM : INK} strokeWidth={7} />
          </g>
        );
      })}
      <Mascot x={540} y={lerp(sp(f, land), 0, 1, -300, 620) - jump} s={0.74} f={f} mood="happy" c={TEA} left={[-190, -120]} right={[190, -120]} />
    </g>
  );
};

const Bed = ({ f }) => {
  const go = lerp(f, 10, 52, 560, 1270);
  return (
    <g>
      <rect x={90} y={450} width={330} height={360} rx={24} fill="#4B3A86" {...L} />
      <path transform="translate(255 630) scale(0.75)" d="M40 -110 A112 112 0 1 0 104 52 A92 92 0 0 1 40 -110 Z" fill={YEL} />
      <path d="M720 1300 L720 560 L1000 500 L1000 1300 Z" fill={ORA} {...L} />
      <path d="M790 1300 L790 610 L1080 610 L1080 1300 Z" fill={YEL} {...L} />
      <rect x={0} y={1296} width={1080} height={700} fill="#4B3A86" />
      <path d="M0 1296 L1080 1296" {...L} />
      <Phone x={go} y={1120 - Math.abs(Math.sin(f / 2.4)) * 24} s={0.66} rot={Math.sin(f / 2.4) * 8} f={0} id="ph4" face legs />
      <rect x={-30} y={900} width={60} height={400} rx={20} fill={ORA} {...L} />
      <rect x={20} y={1090} width={540} height={150} rx={30} fill={CREAM} {...L} />
      <rect x={40} y={1020} width={230} height={96} rx={44} fill="#fff" {...L} />
      <Mascot x={215} y={975} s={0.82} f={f} mood="sleep" c={TEA} legs={false} left={[-130, 90]} right={[160, 90]} />
      <path d={`M130 1240 L130 1120 Q330 ${1050 + Math.sin(f / 9) * 10} 566 1110 L566 1240 Z`} fill={PIN} {...L} />
      {[0, 1, 2].map((i) => {
        const life = (f + i * 16) % 48;
        return <Txt key={i} x={360 + life * 2.4} y={860 - life * 5} size={60 + life} fill={CREAM} opacity={lerp(life, 30, 48, 1, 0)}>Z</Txt>;
      })}
    </g>
  );
};

const Ask = ({ f }) => {
  const pills = [["أقرا", TEA, 250, 500], ["أتمرن", PIN, 820, 470], ["ويا أهلي", YEL, 540, 330]];
  return (
    <g>
      <Rays f={f} fill={YEL} opacity={0.35} />
      {pills.map(([t, c, x, y], i) => (
        <g key={t} transform={`translate(${x} ${y + Math.sin(f / 8 + i * 2) * 12}) scale(${sp(f, 14 + i * 7)}) rotate(${(i - 1) * 5})`}>
          <rect x={-170} y={-72} width={340} height={144} rx={72} fill={c} {...L} />
          <Txt x={0} y={30} size={86} fill={INK}>{t}</Txt>
        </g>
      ))}
      <ellipse cx={540} cy={1290} rx={300} ry={30} fill={INK} opacity={0.18} />
      <Mascot x={540} y={930 - Math.abs(Math.sin(f / 6)) * 60} s={1.45} f={f} mood="happy" look={[0, -8]} left={[-200, -90 + Math.sin(f / 3) * 30]} right={[200, -90 - Math.sin(f / 3) * 30]} />
    </g>
  );
};

export const ART = { scroll: Scroll, hour: Hour, calendar: Calendar, hourglass: Hourglass, daynight: DayNight, books: Books, bed: Bed, ask: Ask };
