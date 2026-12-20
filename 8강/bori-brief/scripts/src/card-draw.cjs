'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { createCanvas } = require('@napi-rs/canvas');

const width = 1080;
const height = 1350;
const fps = 30;
const cycleFrames = 3 * fps;
const frameCount = 2 * cycleFrames;
const titleEdge = 300;
const footerEdge = 1135;


const [columns, values] = fs.readFileSync(path.join(__dirname, '..', 'data.csv'), 'utf8')
  .replace(/^\uFEFF/, '').trim().split(/\r?\n/).map(line => line.split(','));
const row = Object.fromEntries(columns.map((column, index) => [column, values[index]]));
const close = Number(row.당일종가_원);
const previous = Number(row.전일종가_원);
const open = Number(row.당일시가_원);
const low = Number(row.당일저가_원);
const high = Number(row.당일고가_원);
const previousVolume = Number(row.전일거래량_주);
const todayVolume = Number(row.당일거래량_주);
const range = (close - low) / (high - low);
const midpoint = (high + low) / 2;
const format = new Intl.NumberFormat('en-US');
const won = value => format.format(value) + '원';
const shares = value => value % 10000 === 0 ? format.format(value / 10000) + '만 주' : format.format(value) + '주';
const percent = value => format.format(value * 100) + '%';
const delta = value => (value < 0 ? '−' : '+') + won(Math.abs(value));
const quote = {
  name: row.종목명, source: row.자료명, close: won(close), previous: won(previous),
  open: won(open), low: won(low), high: won(high), range, position: percent(range),
  midpoint: won(midpoint), increase: delta(close - previous), decrease: delta(close - open),
  previousVolume: shares(previousVolume), todayVolume: shares(todayVolume),
  volumeGain: shares(todayVolume - previousVolume), volumeRatio: todayVolume / previousVolume,
  volumePercent: percent((todayVolume - previousVolume) / previousVolume),
};

const cards = [
  { key: 'both', title: [won(close - previous) + ' 올랐는데', won(open - close) + ' 내렸다고?'],
    note: '가격은 하나. 어디서부터 비교했을까?' },
  { key: 'red', title: ['어제 종가보다', won(close - previous) + ' 상승'],
    note: '어제 장이 끝난 가격과 비교했어.' },
  { key: 'blue', title: ['오늘 시가보다', won(open - close) + ' 하락'],
    note: '오늘 장이 시작한 가격과 비교했어.' },
  { key: 'pin', title: ['저가와 고가 사이', '종가는 어디쯤?'],
    note: '종가는 중간값 ' + quote.midpoint + '보다 아래야.' },
  { key: 'volume', title: ['오늘 거래량은', quote.volumeGain + ' 늘었어'],
    note: '어제보다 거래량이 ' + quote.volumePercent + ' 늘었어.' },
  { key: 'result', title: ['종가는 하나', '비교 기준은 둘'],
    note: '비교한 가격이 달라서 두 말 다 맞아.' },
];

const art=require('./draw.cjs');
const {sheet,txt,rect,line,rr,place,squirrel}=art;

function drawCard(canvas, index, frame = 0) {
  const card = cards[index];
  const context = canvas.getContext('2d');
  const phase = 2 * Math.PI * (frame % cycleFrames) / cycleFrames;
  const grow = (1 - Math.cos(phase)) / 2;
  const time = 1.52 + .31 * Math.sin(phase);

  art.setContext(context);
  context.save();
  context.lineCap = context.lineJoin = 'round';
  context.imageSmoothingQuality = 'high';
  rect(0, 0, width, height, '#fff8e7');
  context.save();
  context.beginPath();
  context.rect(0, titleEdge - 26, width, footerEdge - titleEdge + 52);
  context.clip();
  context.translate(0, titleEdge);
  art.cardStage(quote,{ key: card.key, phase, grow }, 1, time, 0, frame);
  if (card.key === 'both') {
    rr(263, 728, 554, 89, 44, '#fff7dd', 6, '#3c2929');
    txt('오늘 종가', 385, 771, 40, '#3c2929', 'PB', 185);
    txt(quote.close, 642, 771, 65, '#154e54', 'PB', 294);
  }
  context.restore();

  // Place the original torn paper at both new boundaries, not a cropped short.
  context.drawImage(sheet, 0, 144, width, 326, 0, 0, width, 326);
  context.drawImage(sheet, 0, 1434, width, height - footerEdge + 26,
    0, footerEdge - 26, width, height - footerEdge + 26);
  txt(card.title[0], 540, 99, 104, '#fffdf7', 'BH', 940);
  txt(card.title[1], 540, 220, 113, '#ffe44b', 'BH', 952);

  txt(card.note, 54, 1194, 46, '#fffdf7', 'PB', 805, 0, '#171719', 'left');
  line(54, 1238, 860, 1238, 2, '#ffffff30');
  txt(quote.name + ' · ' + quote.source + ' · ' + (index + 1) + '/6',
    55, 1280, 37, '#ded8ce', 'PM', 798, 0, '#171719', 'left');
  place(965, 1234, 1, 0, () => squirrel(0, 0, .39, time, 'look',
    -.07+.08*Math.sin(phase), .08+.25*grow, .2, -1, true));
  context.restore();
  return canvas;
}

function caption(short = false) {
  const lines = [
    cards[0].title.join(' '),
    '',
    quote.name + '의 오늘 종가는 ' + quote.close + '.',
    '어제 종가 ' + quote.previous + '보다 ' + quote.increase + ', 오늘 시가 ' + quote.open + '보다 ' + quote.decrease + '.',
    '저가 ' + quote.low + '에서 고가 ' + quote.high + '까지의 범위에서 ' + quote.position + ' 지점으로, 중간값보다 낮아요.',
    '거래량은 ' + quote.previousVolume + '에서 ' + quote.todayVolume + '로 ' + quote.volumeGain + '(' + quote.volumePercent + ') 늘었어요.',
    '',
    '종가는 하나, 비교 기준은 둘.',
    '자료: ' + quote.source,
  ];
  if (!short) lines.splice(4, 0, '시가는 장이 시작한 가격, 종가는 장이 끝난 가격이에요.');
  return lines.join('\n') + '\n';
}

module.exports = { width, height, fps, cycleFrames, frameCount, cards, drawCard, caption, createCanvas };
