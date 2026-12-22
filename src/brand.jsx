import React from "react";
import { Still, registerRoot } from "remotion";
import { loadFont } from "@remotion/google-fonts/Lalezar";

loadFont("normal", { weights: ["400"], subsets: ["arabic", "latin"] });

const INK = "#1B1420", CREAM = "#FFF1D6", YEL = "#FFD23F", ORA = "#FF6B2C", TEA = "#12B5A6", PIN = "#FF4F7B";
const L = { stroke: INK, strokeLinejoin: "round", strokeLinecap: "round" };

const Rays = ({ x, y, r }) => (
  <g transform={`translate(${x} ${y}) rotate(15)`} fill="#FF9430">
    {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M0 0 L${-r * 0.13} ${-r} L${r * 0.13} ${-r} Z`} transform={`rotate(${i * 30})`} />)}
  </g>
);

const Head = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle cx={-86} cy={-126} r={50} fill={YEL} {...L} strokeWidth={14} />
    <circle cx={86} cy={-126} r={50} fill={YEL} {...L} strokeWidth={14} />
    <path d="M0 -150 L0 -180 M-28 -182 L28 -182" fill="none" {...L} strokeWidth={20} />
    <circle r={150} fill={TEA} {...L} strokeWidth={14} />
    <circle r={114} fill={CREAM} {...L} strokeWidth={10} />
    {Array.from({ length: 12 }, (_, i) => <path key={i} d="M0 -101 L0 -89" {...L} strokeWidth={7} transform={`rotate(${i * 30})`} />)}
    {[-41, 41].map((ex) => (
      <g key={ex}>
        <circle cx={ex} cy={-20} r={31} fill="#fff" {...L} strokeWidth={9} />
        <circle cx={ex + 4} cy={-18} r={17} fill={INK} />
        <circle cx={ex + 10} cy={-25} r={6} fill="#fff" />
      </g>
    ))}
    <path d="M-36 32 Q0 84 36 32 Z" fill={PIN} {...L} strokeWidth={9} />
  </g>
);

const Avatar = () => (
  <svg viewBox="0 0 800 800" width={800} height={800}>
    <rect width={800} height={800} fill={ORA} />
    <Rays x={400} y={420} r={900} />
    <Head x={400} y={440} s={1.55} />
  </svg>
);

const Banner = () => (
  <svg viewBox="0 0 2560 1440" width={2560} height={1440}>
    <rect width={2560} height={1440} fill={ORA} />
    <Rays x={830} y={740} r={2600} />
    <Head x={830} y={752} s={0.98} />
    <g fontFamily="Lalezar" textAnchor="middle" direction="rtl">
      <text x={1480} y={745} fontSize={230} fill={INK}>{"\u0628\u0640 30 \u062b\u0627\u0646\u064a\u0629"}</text>
      <text x={1480} y={868} fontSize={96} fill={CREAM} stroke={INK} strokeWidth={0}>{"\u062d\u064a\u0627\u062a\u0643 \u0628\u0627\u0644\u0623\u0631\u0642\u0627\u0645"}</text>
    </g>
  </svg>
);

registerRoot(() => (
  <>
    <Still id="Avatar" component={Avatar} width={800} height={800} />
    <Still id="Banner" component={Banner} width={2560} height={1440} />
  </>
));
