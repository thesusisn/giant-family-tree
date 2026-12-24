{
const $ = id => document.getElementById(id)
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt()};`)
const flat = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-'’.,()]/g, ' ')
const get = f => fetch('data/' + f).then(r => { if (!r.ok) throw Error(f); return r.json() })
const calm = matchMedia('(prefers-reduced-motion:reduce)')
const isDark = () => getComputedStyle($('panel')).colorScheme.trim() == 'dark' || (document.documentElement.dataset.theme || (matchMedia('(prefers-color-scheme:dark)').matches ? 'dark' : 'light')) == 'dark'
const LINES = ['Hamm', 'Sullivan', 'Deprey', 'Lausier']
const HUE = [[214, 190, 160], [160, 205, 158], [160, 190, 218], [218, 166, 176]]
const STATUS = {v: 'Matched to a WikiTree profile', w: 'Added from WikiTree', x: 'Doubtful link', m: 'Too early to prove', c: 'Shown by a certificate or public record', r: 'Named in a parish register index', '': 'Not confirmed yet'}
let P = [], PL = [], REC = [], ST, BIO, kids, view = 'tree', cur = -1, dark = isDark()

/* ---------- people helpers ---------- */
const life = p => p.hid ? 'Living' : p.by || p.dy ? `${p.by || '?'} – ${p.dy || (p.g < 5 ? '' : '?')}` : 'Dates unknown'
const initials = n => { const w = n.replace(/\(.*?\)/g, '').split(/\s+/).filter(x => /^\p{L}/u.test(x)); return ((w[0] || '?')[0] + (w.length > 1 ? w.at(-1)[0] : '')).toUpperCase() }
const tint = p => p.l < 0 ? '' : `--c:rgb(${HUE[p.l].join(' ')} / ${dark ? .4 : .6})`
const av = (p, s) => `<span class="av ${s || ''}" style="${tint(p)}" aria-hidden="true">${esc(initials(p.n))}</span>`
const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th')
const rel = p => {
  const w = p.s == 'M' ? 'father' : p.s == 'F' ? 'mother' : 'parent'
  return p.g == 0 ? 'You' : p.g == 1 ? w : p.g == 2 ? 'grand' + w : (p.g == 3 ? 'great-' : ord(p.g - 2) + ' great-') + 'grand' + w
}
const row = (i, sub, cls) => `<button class="row ${cls || ''}" data-p="${i}">${av(P[i], 's')}<span><b>${esc(P[i].n)}</b><small>${esc(sub ?? `${life(P[i])} · ${rel(P[i])}`)}</small></span></button>`
// Scans come in bundles of 20, so a gallery screen needs only a few requests.
const packs = {}, scan = async i => {
  const n = Math.floor(i / 20), l = await (packs[n] ||= fetch(`img/p${n}.json`).then(r => r.json()).then(a => Promise.all(a.map(u => fetch(u).then(r => r.blob()).then(b => URL.createObjectURL(b))))).catch(e => { delete packs[n]; throw e }))
  return l[i % 20]
}
const seen = new IntersectionObserver(l => l.forEach(e => { if (!e.isIntersecting) return; seen.unobserve(e.target); const m = e.target.querySelector('img[data-i]'); if (m) scan(+m.dataset.i).then(u => { m.src = u }).catch(() => { m.alt = 'This scan did not load' }) }), {rootMargin: '250px'})
const wire = el => el.querySelectorAll('img[data-i]').forEach(m => seen.observe(m.parentElement))
const wtPhoto = r => { const m = r[7].match(/^(.*)\.(\w+)$/); return `https://www.wikitree.com/photo/${m[2]}/${encodeURIComponent(m[1])}` }
const yearOf = s => +(String(s).match(/\b(1[0-9]{3}|20\d\d)\b/) || [])[1] || 0
const events = p => {
  const o = [], seen = {}
  for (const [k, l] of [['Born', p.b], ['Died', p.d], ['Buried', p.u]]) for (const [a, b, c] of l) {
    const y = yearOf(a), key = k + (y || a) + '|' + (c >= 0 ? c : flat(b).slice(0, 12))
    if (!(a || b) || seen[key]) continue
    seen[key] = 1; o.push({k, a, b, c, y})
  }
  return o
}

/* ---------- pan and zoom, shared by the tree and the map ---------- */
const zoomable = (cv, o) => {
  const z = {x: 0, y: 0, k: 1, w: 0, h: 0, cv, ctx: cv.getContext('2d')}
  let want = 0, anim = 0
  z.draw = () => { if (!want) want = requestAnimationFrame(() => { want = 0; if (!cv.offsetParent && !cv.clientWidth) return; o.draw(z) }) }
  z.at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] }
  z.world = (a, b) => [(a - z.x) / z.k, (b - z.y) / z.k]
  z.zoom = (f, a = z.w / 2, b = z.h / 2) => {
    const k = Math.min(o.max, Math.max(z.min, z.k * f)); f = k / z.k
    z.x = a - (a - z.x) * f; z.y = b - (b - z.y) * f; z.k = k; z.draw(); o.moved?.(z)
  }
  z.go = (wx, wy, k, cx = z.w / 2, cy = z.h / 2) => {
    cancelAnimationFrame(anim); k = Math.min(o.max, Math.max(z.min, k))
    const k0 = z.k, [x0, y0] = z.world(cx, cy), t0 = performance.now(), T = calm.matches ? 1 : 650
    const step = t => {
      const u = Math.min(1, Math.max(0, (t - t0) / T)), e = u < .5 ? 4 * u * u * u : 1 - ((-2 * u + 2) ** 3) / 2
      z.k = k0 * (k / k0) ** e
      const m = Math.abs(k / k0 - 1) < .01 ? e : (1 / k0 - 1 / z.k) / (1 / k0 - 1 / k)
      z.x = cx - (x0 + (wx - x0) * m) * z.k; z.y = cy - (y0 + (wy - y0) * m) * z.k
      o.draw(z); o.moved?.(z); if (u < 1) anim = requestAnimationFrame(step)
    }
    anim = requestAnimationFrame(step)
  }
  const pts = new Map(); let moved = 0
  cv.addEventListener('pointerdown', e => { cancelAnimationFrame(anim); cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, z.at(e)); if (pts.size == 1) moved = 0 })
  cv.addEventListener('pointermove', e => {
    const n = z.at(e), a = pts.get(e.pointerId)
    if (!a) return o.hover(z, n, e)
    if (pts.size == 1) { z.x += n[0] - a[0]; z.y += n[1] - a[1]; z.draw() }
    else {
      const b = [...pts].find(q => q[0] != e.pointerId)[1], d = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1])
      z.x += (n[0] - a[0]) / 2; z.y += (n[1] - a[1]) / 2; z.zoom(d(n, b) / (d(a, b) || 1), (n[0] + b[0]) / 2, (n[1] + b[1]) / 2); moved = 9
    }
    moved += Math.abs(n[0] - a[0]) + Math.abs(n[1] - a[1]); pts.set(e.pointerId, n); if (moved > 6) o.leave()
  })
  const up = e => { if (pts.delete(e.pointerId) && !pts.size && moved < 7 && e.type == 'pointerup') o.click(z, z.at(e)) }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up)
  cv.addEventListener('pointerleave', () => o.leave())
  cv.addEventListener('wheel', e => { e.preventDefault(); cancelAnimationFrame(anim); z.zoom(Math.exp(-Math.max(-80, Math.min(80, e.deltaY)) * (e.ctrlKey ? .012 : .0035)), ...z.at(e)) }, {passive: false})
  const ro = new ResizeObserver(() => {
    const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return
    const r = Math.min(2, devicePixelRatio || 1), first = !z.w; cv.width = w * r; cv.height = h * r; z.r = r
    const dx = (w - z.w) / 2, dy = (h - z.h) / 2; z.w = w; z.h = h
    if (first || z.k <= z.min * 1.01) o.fit(z); else { z.x += dx; z.y += dy }
    o.draw(z); o.moved?.(z)
  }); ro.observe(cv)
  return z
}
const tip = (html, e) => { const t = $('tip'); t.hidden = !html; if (html) { t.innerHTML = html; const w = t.offsetWidth; t.style.left = Math.min(innerWidth - w - 8, Math.max(8, e.clientX - w / 2)) + 'px'; t.style.top = (e.clientY > 80 ? e.clientY - t.offsetHeight - 14 : e.clientY + 22) + 'px' } }

/* ---------- fan chart ---------- */
const R0 = 62, W = 62, NEAR = 19, FAR = 26, rad = n => R0 + W * Math.min(n, NEAR) + FAR * Math.max(0, n - NEAR), // rings past the 19th are thinner
  SPAN = 3.75, A0 = -Math.PI / 2 - SPAN / 2
let cells = [], rings = [], cellOf = [], fan, depth = 99, tone = 'family', hot = -1, trail = new Set(), maxG = 0
const layout = () => {
  const size = P.map(() => 1); P.map((p, i) => i).sort((x, y) => P[y].g - P[x].g).forEach(i => { if (P[i].c >= 0) size[P[i].c] += size[i] })
  const wt = size.map(s => s ** .74), todo = [[0, A0, A0 + SPAN]]
  while (todo.length) {
    const [i, a, b] = todo.pop(), c = {i, g: P[i].g, a, b}
    cells.push(c); cellOf[i] = c; (rings[c.g] ||= []).push(c); maxG = Math.max(maxG, c.g)
    const k = kids[i], t = k.reduce((s, j) => s + wt[j], 0); let q = a
    for (const j of k) { const d = (b - a) * wt[j] / t; todo.push([j, q, q + d]); q += d }
  }
  rings.forEach(r => r.sort((x, y) => x.a - y.a))
}
const shade = c => {
  const p = P[c.i], bg = dark ? [21, 23, 20] : [248, 248, 243]
  let h = HUE[Math.max(0, p.l)], f = p.l < 0 ? .3 : Math.max(.3, .95 - .045 * c.g)
  if (tone == 'proof') { h = {v: [98, 160, 140], w: [150, 185, 205], x: [222, 128, 88], m: [205, 175, 215], r: [120, 180, 150], c: [98, 160, 140], '': [190, 190, 180]}[p.st]; f = .85 }
  if (p.k && tone == 'family') { h = [226, 178, 60]; f = p.st == 'w' ? .95 : .5 } // rulers in gold
  if (dark) f *= .62
  if (trail.has(c.i)) f = Math.min(1, f + .35)
  return `rgb(${h.map((v, j) => Math.round(bg[j] + (v - bg[j]) * f))})`
}
const arcText = (g, s, r, a, up) => { // letters set along a ring
  const w = [...s].map(ch => g.measureText(ch).width), tot = w.reduce((x, y) => x + y, 0), d = up ? 1 : -1; let t = a - d * tot / 2 / r
  ;[...s].forEach((ch, i) => { t += d * w[i] / 2 / r; g.save(); g.rotate(t); g.translate(r, 0); g.rotate(up ? Math.PI / 2 : -Math.PI / 2); g.fillText(ch, 0, 0); g.restore(); t += d * w[i] / 2 / r })
}
const cut = (g, s, w) => { if (g.measureText(s).width <= w) return s; while (s.length > 2 && g.measureText(s + '…').width > w) s = s.slice(0, -1); return s.trim() + '…' }
const drawFan = z => {
  const g = z.ctx, k = z.k, ink = dark ? '#ecebe3' : '#2b2f28', bg = dark ? '#151714' : '#f8f8f3'
  g.setTransform(z.r, 0, 0, z.r, 0, 0); g.clearRect(0, 0, z.w, z.h); g.translate(z.x, z.y)
  const far = Math.hypot(Math.max(Math.abs(z.x), Math.abs(z.w - z.x)), Math.max(Math.abs(z.y), Math.abs(z.h - z.y)))
  const inX = z.x > -60 && z.x < z.w + 60 && z.y > -60 && z.y < z.h + 60
  let lo = -9, hi = 9 // the part of the circle on screen
  if (!inX) { const cs = [[0, 0], [z.w, 0], [0, z.h], [z.w, z.h]].map(([x, y]) => Math.atan2(y - z.y, x - z.x)), m = Math.atan2(z.h / 2 - z.y, z.w / 2 - z.x), d = cs.map(a => Math.atan2(Math.sin(a - m), Math.cos(a - m))); const mm = m > Math.PI / 2 ? m - 2 * Math.PI : m; lo = mm + Math.min(...d); hi = mm + Math.max(...d) }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'
  for (let n = 1; n < rings.length && n <= depth; n++) {
    const r1 = rad(n - 1) * k, r2 = rad(n) * k; if (r1 > far) break
    for (const c of rings[n]) {
      if (c.b < lo || c.a > hi) continue
      const p = P[c.i], arc = (c.b - c.a) * (r1 + r2) / 2
      g.beginPath()
      if (arc < 1.2) { g.moveTo(Math.cos(c.a) * r1, Math.sin(c.a) * r1); g.lineTo(Math.cos(c.a) * r2, Math.sin(c.a) * r2); g.strokeStyle = shade(c); g.lineWidth = Math.max(.7, arc); g.stroke(); continue }
      g.arc(0, 0, r1, c.a, c.b); g.arc(0, 0, r2, c.b, c.a, true); g.closePath()
      g.fillStyle = shade(c); g.globalAlpha = p.st == 'x' && tone == 'family' ? .45 : 1; g.fill(); g.globalAlpha = 1
      g.strokeStyle = bg; g.lineWidth = Math.min(1.6, arc * .2); g.stroke()
      if (c.i == hot || c.i == cur) { g.strokeStyle = ink; g.lineWidth = c.i == cur ? 2 : 1.3; g.stroke() }
      const m = (c.a + c.b) / 2, rm = (r1 + r2) / 2, h = r2 - r1
      if (h < 17 || arc < 12) continue
      g.fillStyle = ink
      if (arc > h * 1.45) {
        const f = Math.min(15, h * .32), s = n < 4 && h < 90 ? p.n.split(' ')[0] : p.n; if (f < 7) continue
        g.font = `${f}px Newsreader,Georgia,serif`; const t = cut(g, s, arc - 12), two = h > 48 && arc > 80, up = Math.sin(m) < .25
        arcText(g, t, rm + (two ? (up ? 1 : -1) * f * .6 : 0), m, up)
        if (two) { g.font = `${Math.max(10, f * .75)}px Inter,sans-serif`; g.globalAlpha = .62; arcText(g, cut(g, life(p), arc - 12), rm - (up ? 1 : -1) * f * .65, m, up); g.globalAlpha = 1 }
      } else if (h > 52) {
        const f = Math.min(14, arc * .6, h * .14), two = arc > f * 2.9; if (f < 6.5) continue
        g.save(); g.rotate(m); g.translate(rm, 0); if (Math.cos(m) < 0) g.rotate(Math.PI)
        g.font = `${f}px Newsreader,Georgia,serif`; g.fillText(cut(g, p.n, h - 10), 0, two ? -f * .55 : 0)
        if (two) { g.font = `${f * .8}px Inter,sans-serif`; g.globalAlpha = .62; g.fillText(life(p), 0, f * .65); g.globalAlpha = 1 }
        g.restore()
      }
    }
  }
  const r = (R0 - 5) * k; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = dark ? '#262a24' : '#fff'; g.shadowColor = '#0002'; g.shadowBlur = 18; g.fill(); g.shadowBlur = 0
  if (r > 13) { const f = Math.min(22, r * .42); g.fillStyle = ink; g.font = `${f}px Newsreader,Georgia,serif`; g.fillText(P[0].n.split(' ')[0], 0, 0) }
}
const hitFan = (z, [a, b]) => {
  const [x, y] = z.world(a, b), r = Math.hypot(x, y); if (r < R0) return 0
  const n = r < rad(NEAR) ? Math.floor((r - R0) / W) + 1 : NEAR + Math.floor((r - rad(NEAR)) / FAR) + 1; if (n > depth || !rings[n]) return -1
  let t = Math.atan2(y, x); if (t > Math.PI / 2) t -= 2 * Math.PI
  const c = rings[n].find(c => t >= c.a && t < c.b); return c ? c.i : -1
}
const setTrail = i => { trail = new Set(); for (let j = i; j > 0; j = P[j].c) trail.add(j) }
const fitFan = z => {
  const n = Math.min(depth, maxG), R = rad(n), low = R * Math.sin(SPAN / 2 - Math.PI / 2)
  const top = 70, bot = z.w < 900 ? 128 : 78; z.min = Math.min((z.w - 24) / 2 / R, (z.h - top - bot) / (R + low)); z.k = z.min
  z.x = z.w / 2; z.y = top + (z.h - top - bot - (R + low) * z.k) / 2 + R * z.k
}
const seePerson = i => { // glide to a cell so its name can be read
  const c = cellOf[i], m = (c.a + c.b) / 2, r = c.g ? (rad(c.g - 1) + rad(c.g)) / 2 : 0
  if (c.g > depth) { depth = 99; tools() }
  const k = Math.min(90, Math.max(1.5, 26 / Math.max(1e-4, (c.b - c.a) * r))), wide = innerWidth > 760 && !$('panel').hidden
  fan.go(Math.cos(m) * r, Math.sin(m) * r, c.g ? k : 1.5, wide ? (fan.w - 420) / 2 : fan.w / 2, !wide && !$('panel').hidden ? fan.h * .18 + 20 : fan.h / 2)
}

/* ---------- side panel ---------- */
const X = '<button class="x" data-close aria-label="Close"><svg viewBox="0 0 20 20"><path d="m5 5 10 10M15 5 5 15"/></svg></button>'
const show = html => { const el = $('panel'); el.innerHTML = X + html; el.hidden = false; wire(el); el.scrollTop = 0 }
const close = () => { $('panel').hidden = true; cur = -1; pick = -1; trail.clear(); hot = -1; fan?.draw(); world?.draw() }
const where = (b, c) => c >= 0 ? `<button class="link" data-place="${c}">${esc(b)}</button>` : esc(b)
const strip = l => `<div class="strip">${l.map(r => ST.img ? `<button data-r="${r}" aria-label="${esc(REC[r][1])}"><img data-i="${r}" alt=""></button>` : `<a class="link" href="${wtPhoto(REC[r])}">${esc(REC[r][1])}</a>`).join('')}</div>`
const TAB = {
  Story: (p, i) => {
    const b = BIO && (BIO[i] || [[], []]), ev = events(p), wt = `https://www.wikitree.com/wiki/${encodeURIComponent(p.wt)}`
    return ((!ST.img || p.far) && p.wt && !p.hid && !(b && b[2]) ? `<p><a class="link" href="${wt}">Read the biography and sources on WikiTree</a></p>` : b ? b[0].length ? b[0].map(t => `<p>${esc(t)}</p>`).join('') + (b[2] || p.st == 'c' || !p.wt ? '<p class="sub">Written from records and family papers.</p>' : `<p class="sub">Biography from <a class="link" href="https://www.wikitree.com/wiki/${encodeURIComponent(p.wt)}">WikiTree</a>, in its original language.</p>`) : `<p class="sub">${p.hid ? 'Details of living people are hidden.' : 'Nobody has written a biography for this person yet.'}</p>` : '<p class="sub">Loading the biography…</p>')
      + (p.r ? `<h3>Artifacts</h3>${strip(p.r)}` : '')
      + (ev.length ? '<h3>Life events</h3>' + ev.map(e => `<div class="ev"><time>${esc(e.a || 'No date')}</time><div>${e.k}${e.b ? '<br>' + where(e.b, e.c) : ''}</div></div>`).join('') : '')
  },
  Family: (p, i) => {
    const up = []; for (let j = p.c; j >= 0; j = P[j].c) up.push(j)
    return (kids[i].length ? '<h3>Parents</h3>' + kids[i].map(j => row(j)).join('') : '')
      + (p.c >= 0 ? '<h3>Child in your line</h3>' + row(p.c) : '') + (p.also ? '<h3>You also descend through</h3>' + p.also.map(j => row(j)).join('') : '')
      + (p.sib?.length ? `<h3>Brothers and sisters</h3><ul>${p.sib.map(s => `<li>${esc(s[0])}${s[1] || s[2] ? ` <span class="sub">${s[1] || '?'} – ${s[2] || '?'}</span>` : ''}</li>`).join('')}</ul>` : '')
      + (up.length > 1 ? `<details><summary>The whole path to you</summary>${up.map(j => row(j)).join('')}</details>` : '') || '<p class="sub">No relatives recorded.</p>'
  },
  Sources: (p, i) => {
    const s = BIO?.[i]?.[1] || []
    return (!ST.img || p.far) && p.wt && !BIO?.[i]?.[2] ? `<p><a class="link" href="https://www.wikitree.com/wiki/${encodeURIComponent(p.wt)}">See the sources on WikiTree</a></p>` : !BIO ? '<p class="sub">Loading the sources…</p>' : s.length ? `<ol>${s.map(([t, u]) => `<li>${esc(t)}${/^https?:/.test(u) ? `<br><a class="link" href="${esc(u)}">Open source</a>` : ''}</li>`).join('')}</ol><p class="sub">${p.st == 'c' ? 'I read each of these.' : 'Listed on this person’s WikiTree profile. I did not open each one.'}</p>` : '<p class="sub">No sources found for this person.</p>'
  },
  Notes: p => (p.fc?.length ? '<h3>Fact check</h3>' + p.fc.map(t => `<p>${esc(t)}</p>`).join('') : '<p class="sub">The fact check raised nothing about this person.</p>') + (p.a?.length ? `<h3>Also written as</h3><p>${p.a.map(esc).join(', ')}</p>` : '')
}
let tab = 'Story'
const person = (i, fly) => {
  const p = P[i]; cur = i; pick = -1; setTrail(i)
  show(`<div class="who">${av(p)}<div><h2>${esc(p.n)}</h2><div class="sub">${life(p)} · ${rel(p)}</div></div></div>
    <span class="badge x-${p.st == 'x' ? '' : 'ok'}">${p.g ? (p.l >= 0 ? LINES[p.l] + ' side · ' : '') + STATUS[p.st] : 'The start of the tree'}</span>
    <div class="acts"><button data-see="${i}">Show in tree</button>${p.g ? '<button data-path>Family path</button>' : ''}</div>
    <div class="seg">${Object.keys(TAB).map(t => `<button data-tab="${t}" aria-pressed="${t == tab}">${t}${t == 'Notes' && p.fc ? ` (${p.fc.length})` : ''}</button>`).join('')}</div><div id="body">${TAB[tab](p, i)}</div>`)
  if (fly && view == 'tree') seePerson(i); fan?.draw()
}
const setTab = t => { tab = t; $('panel').querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-pressed', b.dataset.tab == t)); $('body').innerHTML = TAB[t](P[cur], cur); wire($('body')) }

/* ---------- artifacts ---------- */
let galMode = 'Gallery', kind = 'All', size = 190
const picks = () => REC.map((r, i) => i).filter(i => kind == 'All' || REC[i][2] == kind)
const gallery = () => {
  const el = $('gal'), l = picks(), pic = galMode == 'Gallery' && ST.img; el.className = pic ? '' : 'list'; el.style.setProperty('--w', innerWidth < 621 ? '' : size + 'px')
  el.innerHTML = l.map(i => { const r = REC[i]
    return pic ? `<button class="art" data-r="${i}" style="--r:${(i * 37 % 7 - 3) * .55}deg" aria-label="${esc(r[1])}"><img data-i="${i}" alt=""></button>`
      : `<${ST.img ? `button data-r="${i}"` : `a href="${wtPhoto(r)}"`} class="row"><span><b>${esc(r[1])}</b><small>${esc(r[6].slice(0, 3).map(w => P[w].n).join(', '))}</small></span><span>${esc(r[3] || 'No date')}</span></${ST.img ? 'button' : 'a'}>` }).join('')
  wire(el)
}
/* ---------- record viewer ---------- */
let vl = [], vi = 0, vz = {k: 1, x: 0, y: 0}
const vset = () => { $('vimg').style.transform = `translate(${vz.x}px,${vz.y}px) scale(${vz.k})`; $('vpct').textContent = Math.round(vz.k * 100) + '%' }
const vzoom = f => { const k = Math.min(8, Math.max(1, vz.k * f)); f = k / vz.k; vz = k == 1 ? {k, x: 0, y: 0} : {k, x: vz.x * f, y: vz.y * f}; vset() }
const record = (i, list) => {
  vl = list || vl; vi = vl.indexOf(i); const r = REC[i], v = $('viewer')
  const im = $('vimg'); im.removeAttribute('src'); im.alt = r[1]; scan(i).then(u => { if (vl[vi] == i) im.src = u }).catch(() => {}); vz = {k: 1, x: 0, y: 0}; vset()
  $('vcount').textContent = `${vi + 1} / ${vl.length}`; $('vtitle').textContent = r[1]; $('vsrc').textContent = [r[2], r[3]].filter(Boolean).join(' · ')
  $('vside').innerHTML = `<span class="sub">${esc([r[2], r[3] || 'no date given'].join(' · '))}</span><h2>${esc(r[1])}</h2>${r[6].map(w => row(w)).join('')}${r[7] ? `<p><a class="link" href="${wtPhoto(r)}">See it on WikiTree</a></p>` : '<p class="sub">From your own family papers</p>'}`
  if (!v.open) { v.classList.toggle('info', innerWidth > 900); v.showModal() }
}
const step = d => record(vl[(vi + d + vl.length) % vl.length])

/* ---------- timeline ---------- */
let tlMode = 'Stories', cent = 1600
const timeline = () => {
  const el = $('tl')
  if (tlMode == 'Stories') {
    el.innerHTML = ST.stories.map(s => `<div class="story"><div class="yr">${s.y}</div><div class="in ${s.i != null && ST.img ? '' : 'no'}">${s.i != null && ST.img ? `<button data-r="${s.i}" aria-label="Open the record"><img data-i="${s.i}" alt="${esc(REC[s.i][1])}"></button>` : ''}<div><h2>${esc(s.t)}</h2><p>${esc(s.x)}</p><div class="ppl">${s.p.map(i => `<button data-p="${i}">${av(P[i], 's')}${esc(P[i].n)}</button>`).join('')}</div></div></div></div>`).join('')
    wire(el); return
  }
  const by = {}; P.forEach((p, i) => events(p).forEach(e => { if (Math.floor(e.y / 100) * 100 == cent) (by[e.y] ||= []).push([i, e]) }))
  el.innerHTML = `<div class="chips">${[...new Set(P.flatMap(p => events(p).map(e => Math.floor(e.y / 100) * 100)))].filter(c => c >= 0).sort((a, b) => a - b).map(c => `<button data-cent="${c}" aria-pressed="${c == cent}">${c ? c + 's' : 'Before 100'}</button>`).join('')}</div>`
    + Object.keys(by).sort().map(y => `<div class="yrs"><b>${y}</b><div>${by[y].map(([i, e]) => row(i, `${e.k}${e.b ? ', ' + e.b : ''}`)).join('')}</div></div>`).join('')
}

/* ---------- places ---------- */
let world, shapes = {}, years = 'all', pick = -1, bubbles = [], at = []
const merc = (la, lo) => [lo, -Math.log(Math.tan(Math.PI / 4 + la * Math.PI / 360)) * 180 / Math.PI]
const tally = () => { at = PL.map(() => []); const [a, b] = years == 'all' ? [0, 9999] : years.split('-').map(Number); P.forEach((p, i) => events(p).forEach(e => { if (e.c >= 0 && (years == 'all' || e.y >= a && e.y <= b)) at[e.c].push([i, e]) })) }
const loadMap = async () => {
  for (const [t, s] of await get('map.json')) {
    const q = new Path2D; let a = 999, b = 999, c = -999, d = -999
    for (let i = 0; i < s.length; i += 2) { const [x, y] = merc(Math.max(-84, s[i + 1]), s[i]); i ? q.lineTo(x, y) : q.moveTo(x, y); a = Math.min(a, x); c = Math.max(c, x); b = Math.min(b, y); d = Math.max(d, y) }
    (shapes[t] ||= []).push([q, a, b, c, d])
  }
  world.draw()
}
const drawMap = z => {
  const g = z.ctx, k = z.k, C = dark ? {w: '#1d2b2e', l: '#191b17', b: '#3c4139', t: '#d8d8cd', d: '#8fb7a4', n: '#10130f'} : {w: '#d6e4e6', l: '#f8f8f1', b: '#d5d3c5', t: '#33372f', d: '#28493f', n: '#fff'}
  g.setTransform(z.r, 0, 0, z.r, 0, 0); g.fillStyle = C.w; g.fillRect(0, 0, z.w, z.h)
  const [x1, y1] = z.world(0, 0), [x2, y2] = z.world(z.w, z.h), see = s => s[3] > x1 && s[1] < x2 && s[4] > y1 && s[2] < y2
  g.setTransform(z.r * k, 0, 0, z.r * k, z.x * z.r, z.y * z.r)
  g.fillStyle = C.l; for (const s of shapes.land || []) if (see(s)) g.fill(s[0])
  g.strokeStyle = C.b; g.lineWidth = 1 / k; for (const s of shapes.borders || []) if (see(s)) g.stroke(s[0])
  if (k > 14) { g.lineWidth = .6 / k; for (const s of shapes.states || []) if (see(s)) g.stroke(s[0]) }
  g.fillStyle = C.w; for (const s of shapes.lakes || []) if (see(s) && (s[3] - s[1]) * k > 3) g.fill(s[0])
  if (k > 12) { g.strokeStyle = C.w; g.lineWidth = Math.min(3, k / 30) / k; for (const s of shapes.rivers || []) if (see(s)) g.stroke(s[0]) }
  g.setTransform(z.r, 0, 0, z.r, 0, 0)
  bubbles = []
  const order = PL.map((_, i) => i).filter(i => at[i].length).sort((a, b) => at[b].length - at[a].length)
  for (const i of order) {
    const [wx, wy] = merc(PL[i][1], PL[i][2]), x = wx * k + z.x, y = wy * k + z.y, n = at[i].length
    const c = k < 3000 && bubbles.find(c => Math.hypot(c.x - x, c.y - y) < 42)
    if (c) { c.n += n; c.l.push(i) } else bubbles.push({x, y, n, l: [i]})
  }
  const used = []; g.textAlign = 'center'; g.textBaseline = 'middle'
  for (const c of bubbles) {
    if (c.x < -30 || c.x > z.w + 30 || c.y < -30 || c.y > z.h + 30) continue
    c.r = Math.min(24, 8 + 2.3 * Math.log2(c.n + 1)); const on = c.l.includes(pick) || c == z.over
    g.beginPath(); g.arc(c.x, c.y, c.r, 0, 7); g.fillStyle = on ? '#a9643b' : C.d; g.fill(); used.push([c.x - c.r, c.y - c.r, c.x + c.r, c.y + c.r])
    g.fillStyle = on ? '#fff' : C.n; g.font = `500 ${c.n > 999 ? 11 : 12}px Inter,sans-serif`; g.fillText(c.n, c.x, c.y + .5)
  }
  g.font = '13px Inter,sans-serif'
  for (const c of bubbles) {
    if (!c.r) continue
    const s = PL[c.l[0]][0], w = g.measureText(s).width / 2 + 3, y = c.y + c.r + 10, b = [c.x - w, y - 8, c.x + w, y + 8]
    if (used.some(u => b[0] < u[2] && b[2] > u[0] && b[1] < u[3] && b[3] > u[1])) continue
    used.push(b); g.lineWidth = 3; g.strokeStyle = C.l; g.lineJoin = 'round'; g.strokeText(s, c.x, y); g.fillStyle = C.t; g.fillText(s, c.x, y)
  }
}
const hitMap = (z, [a, b]) => bubbles.find(c => c.r && Math.hypot(c.x - a, c.y - b) < Math.max(20, c.r + 3))
const seePlace = i => { const [x, y] = merc(PL[i][1], PL[i][2]), wide = innerWidth > 760; world.go(x, y, Math.max(world.k, 220), wide ? (world.w - 420) / 2 : world.w / 2, wide ? world.h / 2 : world.h * .2) }
const place = (i, fly) => {
  pick = i; cur = -1; const l = at[i], ys = l.map(q => q[1].y).filter(Boolean), who = [...new Set(l.map(q => q[0]))], recs = [...new Set(who.flatMap(w => P[w].r || []))].slice(0, 14)
  show(`<h2>${esc(PL[i][0])}</h2><p class="sub">${ys.length ? Math.min(...ys) + ' – ' + Math.max(...ys) + ' · ' : ''}${who.length} ${who.length == 1 ? 'person' : 'people'} · ${l.length} event${l.length == 1 ? '' : 's'}</p>
    ${recs.length ? '<h3>Records of people here</h3>' + strip(recs) : ''}<h3>People and events</h3>${l.sort((a, b) => a[1].y - b[1].y).map(([p, e]) => row(p, `${e.k} ${e.a || ''}`)).join('') || '<p class="sub">Nothing in the years you picked.</p>'}`)
  if (fly) seePlace(i); world.draw()
}
const fitMap = z => { z.min = Math.max(z.w / 360, z.h / 300); const [x, y] = merc(47.3, -67.5); z.k = Math.min(60, Math.max(z.min, z.w / 26)); z.x = z.w / 2 - x * z.k; z.y = z.h / 2 - y * z.k }

/* ---------- summary ---------- */
const summary = () => {
  const link = t => esc(t).replace(/\[([^|\]]+)\|(\w+)\]/g, (m, a, b) => b == 'royal' ? `<button class="link" data-royal>${a}</button>` : `<button class="link" data-p="${b}">${a}</button>`)
  $('sum').innerHTML = '<h1>The Hamm family</h1>' + ST.chapters.map((c, i) => `<section id="ch${i}"><span class="k">${esc(c.k)}</span><h2>${esc(c.t)}</h2>${c.i != null && ST.img ? `<figure><button data-r="${c.i}" aria-label="Open the record"><img data-i="${c.i}" alt="${esc(c.c)}"></button><figcaption>${esc(c.c)}</figcaption></figure>` : ''}${c.b.map(t => `<p>${link(t)}</p>`).join('')}</section>`).join('')
    + `<section id="ch${ST.chapters.length}"><span class="k">Fact check</span><h2>How sure is this?</h2><div class="facts">${[['v', 'from your tree, matched to WikiTree'], ['w', 'more, added from WikiTree'], ...(ST.stat.c ? [['c', 'shown by a certificate or public record']] : []), ...(ST.stat.r ? [['r', 'named in a parish register index']] : []), ['', 'not confirmed yet'], ['x', 'doubtful'], ['m', 'too early to prove']].map(([k, t]) => `<div><b>${(ST.stat[k] || 0).toLocaleString()}</b><span>${t}</span></div>`).join('')}</div>
    <p>A match means a WikiTree profile agrees with your tree on name, dates and family. It does not mean I read the original record.</p>${ST.out ? `<p>I checked every parent and child link by date. ${ST.out.toLocaleString()} people sat behind links that were wrong or impossible, such as a parent who died before the child was born. I took them out and left a note on the child.</p>` : ''}${ST.bad.length ? `<p>The links below look wrong. Everyone behind them is marked doubtful.</p>${ST.bad.map(i => row(i)).join('')}` : ''}
    <p style="margin-top:22px">Biographies and scans come from WikiTree and its volunteers. Map points are the town or parish, not the exact address.</p></section>`
  wire($('sum'))
  $('rail').innerHTML = [...ST.chapters.map(c => c.t), 'How sure is this?'].map((t, i) => `<a href="#summary" data-ch="${i}" aria-label="${esc(t)}" title="${esc(t)}"></a>`).join('')
  const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) $('rail').querySelectorAll('a').forEach(a => a.toggleAttribute('aria-current', 'ch' + a.dataset.ch == e.target.id)) }), {root: $('v-summary'), rootMargin: '-30% 0px -60%'})
  $('sum').querySelectorAll('section').forEach(s => io.observe(s))
}
const royal = () => {
  cur = -1; pick = -1
  const sure = i => ({x: ' · uncertain link', m: ' · too early to prove'})[P[i].st] || (P[i].fc?.some(t => t.includes('Anne Couvent')) ? ' · one part questioned' : '')
  const all = P.map((p, i) => i).filter(i => P[i].k).sort((a, b) => (P[b].by || P[b].dy) - (P[a].by || P[a].dy))
  show(`<h2>Your royal lines</h2><p class="sub" style="margin:10px 0 14px">The older part of each line comes from published research and WikiTree. I did not read the original papers.</p>${ST.royal.map((r, i) => `<details${i ? '' : ' open'} style="margin:0 0 14px"><summary>${esc(r.t)}</summary><p class="sub">${r.low.length - 1} generations back</p><p style="margin:8px 0">${esc(r.p)}</p><p><a class="link" href="${r.src[1]}">${esc(r.src[0])}</a></p>${[...r.low].reverse().map(j => row(j)).join('')}</details>`).join('')}
    <details style="margin:0 0 14px"><summary>${all.length} kings, queens and emperors</summary><p class="sub" style="margin:8px 0">The best-known rulers behind these lines, newest first. They are gold in the tree. “One part questioned” means the line runs only through Anne Couvent.</p>${all.map(i => row(i, `${life(P[i])} · ${P[i].g} generations back${sure(i)}`)).join('')}</details>`)
}

/* ---------- search ---------- */
let index
const find = () => {
  const q = flat($('q').value).trim().split(/\s+/).filter(Boolean)
  index ||= P.map(p => flat([p.n, ...(p.a || [])].join(' ')))
  if (!q.length) return $('res').innerHTML = (ST.pick || []).filter(i => P[i]).map(i => row(i)).join('')
  const hit = P.map((p, i) => i).filter(i => q.every(w => index[i].includes(w) || String(P[i].by || '').startsWith(w))).sort((a, b) => P[a].g - P[b].g), pl = PL.map((p, i) => i).filter(i => q.every(w => flat(PL[i][0]).includes(w))).slice(0, 5)
  $('res').innerHTML = pl.map(i => `<button class="row" data-place="${i}"><span class="av s" aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M10 17s5-4.6 5-9a5 5 0 0 0-10 0c0 4.4 5 9 5 9Z"/><circle cx="10" cy="8" r="1.5"/></svg></span><span><b>${esc(PL[i][0])}</b><small>Place</small></span></button>`).join('') + hit.slice(0, 60).map(i => row(i)).join('') + (hit.length > 60 ? `<p class="sub">Showing 60 of ${hit.length}. Type more to narrow it.</p>` : '') || '<p class="sub">Nobody and nowhere by that name.</p>'
}
const openSearch = () => { if ($('viewer').open) return; $('search').showModal(); find(); $('q').select() }

/* ---------- views ---------- */
const seg = (l, on) => `<div class="seg pill">${l.map(t => `<button data-seg="${t}" aria-pressed="${t == on}">${t}</button>`).join('')}</div>`
const opts = (id, label, l, v) => `<select id="${id}" aria-label="${label}">${l.map(([a, t]) => `<option value="${a}" ${a == v ? 'selected' : ''}>${t}</option>`).join('')}</select>`
const tools = () => {
  const zoom = '<div class="zoom pill"><button data-zoom="0.67" aria-label="Zoom out">−</button><span id="pct"></span><button data-zoom="1.5" aria-label="Zoom in">+</button></div>'
  $('mid').innerHTML = view == 'artifacts' && ST.img ? seg(['Gallery', 'Index'], galMode) : view == 'timeline' ? seg(['Stories', 'All events'], tlMode) : ''
  $('tools').innerHTML = view == 'tree' ? opts('depth', 'Generations shown', [[99, maxG + ' generations'], [5, '5 generations'], [8, '8 generations'], [12, '12 generations'], [19, '19 generations'], [30, '30 generations']], depth) + opts('tone', 'Colour', [['family', 'By family'], ['proof', 'By proof']], tone) + zoom
    : view == 'places' ? opts('years', 'Years', [['all', 'All years'], ['0-1599', 'Before 1600'], ['1600-1699', '1600s'], ['1700-1799', '1700s'], ['1800-1899', '1800s'], ['1900-2100', '1900s on']], years) + opts('jump', 'Region', [['', 'Go to'], ['47.3,-67.5,26', 'Québec and Maine'], ['47.5,1,14', 'France'], ['52.3,-1,8', 'England'], ['54.1,19,5', 'Vistula Delta'], ['47.4,35.2,6', 'South Russia'], ['-33.8,151,4', 'Sydney'], ['30,0,360', 'Whole world']], '') + zoom
    : view == 'artifacts' ? opts('kind', 'Kind of record', [['All', `All ${REC.length}`], ...Object.entries(REC.reduce((o, r) => (o[r[2]] = (o[r[2]] || 0) + 1, o), {})).sort((a, b) => b[1] - a[1]).map(([k, n]) => [k, `${k} (${n})`])], kind) + (galMode == 'Gallery' && ST.img ? zoom : '') : ''
  pct()
}
const pct = () => { const e = $('pct'); if (e) e.textContent = view == 'tree' ? Math.round(fan.k * 100) + '%' : view == 'places' ? Math.round(world.k / world.min * 100) + '%' : Math.round(size / 1.9) + '%' }
const route = () => {
  const v = location.hash.slice(1), prev = view; view = ['tree', 'artifacts', 'timeline', 'places', 'summary'].includes(v) ? v : 'tree'
  if (prev != view) close(); tip()
  for (const s of document.querySelectorAll('.view')) s.hidden = s.id != 'v-' + view
  for (const a of $('tabs').children) a.toggleAttribute('aria-current', a.hash == '#' + view)
  if (view == 'places' && !world) { tally(); world = zoomable($('map'), {max: 4000, fit: fitMap, draw: drawMap, moved: pct, leave: () => { tip(); world.over = null }, hover: (z, p, e) => { const c = hitMap(z, p); z.cv.classList.toggle('hit', !!c); if (c != z.over) { z.over = c; z.draw() } tip(c && `${esc(PL[c.l[0]][0])}${c.l.length > 1 ? ` and ${c.l.length - 1} more` : ''}<small>${c.n} event${c.n == 1 ? '' : 's'}</small>`, e) },
    click: (z, p) => { const c = hitMap(z, p); if (!c) return close(); if (c.l.length == 1) return place(c.l[0]); const w = c.l.map(i => merc(PL[i][1], PL[i][2])), a = [0, 1].map(d => [Math.min(...w.map(q => q[d])), Math.max(...w.map(q => q[d]))]); z.go((a[0][0] + a[0][1]) / 2, (a[1][0] + a[1][1]) / 2, Math.max(z.k * 1.8, Math.min(z.w * .6 / (a[0][1] - a[0][0] + 1e-4), z.h * .6 / (a[1][1] - a[1][0] + 1e-4)))) }})
    world.min = 1; loadMap().catch(() => { $('load').textContent = 'The map outline did not load. Reload the page to try again.'; $('load').hidden = false }) }
  if (view == 'artifacts' && !$('gal').firstChild) gallery()
  if (view == 'timeline' && !$('tl').firstChild) timeline()
  if (view == 'summary' && !$('sum').firstChild) summary()
  tools(); (view == 'tree' ? fan : world)?.draw()
}
const goto = (v, then) => { if (view != v) { location.hash = v; route() } requestAnimationFrame(() => requestAnimationFrame(then)) }

/* ---------- events ---------- */
document.addEventListener('click', e => {
  const b = e.target.closest('button,a'); if (!b) return; const d = b.dataset
  if ('close' in d) return close()
  if (d.r) return record(+d.r, b.closest('#gal') ? picks() : b.closest('.strip') ? [...b.parentNode.querySelectorAll('[data-r]')].map(x => +x.dataset.r) : [+d.r])
  if (d.p) { const s = !!b.closest('#search'); $('search').close(); $('viewer').close(); tab = 'Story'; if (s && view != 'tree') return goto('tree', () => person(+d.p, true)); person(+d.p, true); return $('panel').focus() }
  if (d.place) { $('search').close(); return goto('places', () => place(+d.place, true)) }
  if (d.see) { const i = +d.see; return goto('tree', () => { person(i, true) }) }
  if ('path' in d) { setTab('Family'); $('body').querySelector('details')?.setAttribute('open', ''); return }
  if (d.tab) return setTab(d.tab)
  if ('royal' in d) return royal()
  if (d.ch) { e.preventDefault(); return $('ch' + d.ch).scrollIntoView({behavior: calm.matches ? 'auto' : 'smooth'}) }
  if (d.cent) { cent = +d.cent; return timeline() }
  if (d.seg) { if (view == 'timeline') { tlMode = d.seg; timeline(); $('v-timeline').scrollTop = 0 } else { galMode = d.seg; gallery() } return tools() }
  if (d.zoom) { if (view == 'artifacts') { size = Math.min(420, Math.max(110, size * (d.zoom > 1 ? 1.25 : .8))); $('gal').style.setProperty('--w', size + 'px'); return pct() } const z = view == 'tree' ? fan : world; const [x, y] = z.world(z.w / 2, z.h / 2); z.go(x, y, z.k * d.zoom) }
})
$('tools').addEventListener('change', e => {
  const v = e.target.value
  if (e.target.id == 'depth') { depth = +v; fitFan(fan); fan.draw(); pct() }
  if (e.target.id == 'tone') { tone = v; fan.draw() }
  if (e.target.id == 'kind') { kind = v; gallery(); $('v-artifacts').scrollTop = 0 }
  if (e.target.id == 'years') { years = v; tally(); if (pick >= 0) place(pick); world.draw() }
  if (e.target.id == 'jump' && v) { const [a, b, w] = v.split(',').map(Number), [x, y] = merc(a, b); close(); world.go(x, y, world.w / w); e.target.value = '' }
})
$('find').onclick = openSearch; $('q').oninput = find
$('search').onclick = e => { if (e.target == $('search')) $('search').close() }
$('q').onkeydown = e => { if (e.key == 'Enter') { e.preventDefault(); $('res').querySelector('button')?.click() } }
$('vclose').onclick = () => $('viewer').close(); $('vprev').onclick = () => step(-1); $('vnext').onclick = () => step(1)
$('vinfo').onclick = () => $('viewer').classList.toggle('info'); $('vin').onclick = () => vzoom(1.5); $('vout').onclick = () => vzoom(1 / 1.5)
$('stage').addEventListener('wheel', e => { e.preventDefault(); vzoom(Math.exp(-e.deltaY * .003)) }, {passive: false})
const vp = new Map
$('stage').onpointerdown = e => { $('stage').setPointerCapture(e.pointerId); vp.set(e.pointerId, [e.clientX, e.clientY]) }
$('stage').onpointermove = e => {
  const a = vp.get(e.pointerId); if (!a) return; const n = [e.clientX, e.clientY]
  if (vp.size == 2) { const b = [...vp].find(q => q[0] != e.pointerId)[1]; vzoom(Math.hypot(n[0] - b[0], n[1] - b[1]) / (Math.hypot(a[0] - b[0], a[1] - b[1]) || 1)) }
  else if (vz.k > 1) { vz.x += n[0] - a[0]; vz.y += n[1] - a[1]; vset() }
  vp.set(e.pointerId, n)
}
$('stage').onpointerup = $('stage').onpointercancel = e => vp.delete(e.pointerId)
addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key == 'k' || e.key == '/' && !/INPUT|SELECT/.test(e.target.tagName)) { e.preventDefault(); return openSearch() }
  if ($('viewer').open) { if (e.key == 'ArrowLeft') step(-1); if (e.key == 'ArrowRight') step(1) }
  else if (e.key == 'Escape' && !$('search').open) close()
})
addEventListener('hashchange', route)
const theme = () => { dark = isDark(); fan?.draw(); world?.draw() }
const mo = new MutationObserver(theme); mo.observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']})
matchMedia('(prefers-color-scheme:dark)').addEventListener('change', theme)

/* ---------- start ---------- */
Promise.all([get('people.json'), get('places.json'), get('records.json'), get('story.json')]).then(([a, b, c, d]) => {
  P = a; PL = b; REC = c; ST = d; kids = P.map(() => [])
  P.forEach((p, i) => { if (p.c >= 0) kids[p.c].push(i) }); kids.forEach(k => k.sort((x, y) => (P[x].s == 'F') - (P[y].s == 'F')))
  layout()
  fan = zoomable($('fan'), {max: 90, fit: fitFan, draw: drawFan, moved: pct, leave: () => { tip(); if (hot >= 0) { hot = -1; fan.draw() } },
    hover: (z, p, e) => { const i = hitFan(z, p); z.cv.classList.toggle('hit', i >= 0); if (i != hot) { hot = i; z.draw() } tip(i >= 0 && `${esc(P[i].n)}<small>${life(P[i])}</small>`, e) },
    click: (z, p) => { const i = hitFan(z, p); tip(); tab = 'Story'; i >= 0 ? person(i) : close() }})
  fan.min = .1; $('load').hidden = true; route(); document.fonts?.ready.then(() => fan.draw())
  get('bios.json').then(b => { BIO = b; if (cur >= 0) setTab(tab) }).catch(() => { BIO = [] })
}).catch(() => { $('load').textContent = 'The tree did not load. Reload the page to try again.' })
}
