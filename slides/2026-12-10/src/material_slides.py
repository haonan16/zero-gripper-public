"""December 13 guided-cylinder tests, rendered from the measured summary."""
import json
from pathlib import Path


def solid_finger(pad_mm, color):
    scale, left, top = 8, 30, 245
    width, depth = 80 * scale, 12 * scale
    face = pad_mm * scale
    cylinder_x, radius = left + 40 * scale, 14 * scale
    base = ''
    if depth > face:
        base = (f'<rect x="{left}" y="{top+face}" width="{width}" height="{depth-face}" fill="{color["pla"]}"/>'
                f'<text x="{cylinder_x}" y="{top+face+33}" text-anchor="middle" fill="white">PLA · 6 mm</text>')
    return f'''<svg viewBox="0 0 700 355" width="640" role="img" aria-label="Finger cross-section with a guided cylinder at midspan">
      <circle cx="{cylinder_x}" cy="{top-radius}" r="{radius}" fill="#F0F2F3" stroke="#667079" stroke-width="3"/>
      <text x="{cylinder_x}" y="{top-radius+9}" text-anchor="middle" fill="#414950">Ø28 mm</text>
      <rect x="{left}" y="{top}" width="{width}" height="{face}" fill="{color["tpu"]}"/>
      <text x="{cylinder_x}" y="{top+face/2+9}" text-anchor="middle">TPU-95A · {pad_mm} mm</text>{base}
    </svg>'''


def contact_detail(diameter, height, color):
    # Identical side-view window in each column. Holes are 7 mm along the finger.
    scale, top = 6, 174
    cx = (height - 20) * scale
    r = diameter * scale / 2
    holes = ''.join(f'<ellipse cx="{(z-20)*scale}" cy="{top+18}" rx="21" ry="12" fill="white"/>'
                    for z in range(24, 64, 8))
    return f'''<svg viewBox="0 0 240 247" width="220" role="img" aria-label="Cylinder contact at {height} millimeters from the finger base">
      <circle cx="{cx}" cy="{top-r}" r="{r}" fill="#F0F2F3" stroke="#667079" stroke-width="2"/>
      <rect x="0" y="{top}" width="240" height="36" fill="{color["tpu"]}"/>{holes}
      <rect x="0" y="{top+36}" width="240" height="36" fill="{color["pla"]}"/>
      <path d="M {cx} {top-r} V {top+36}" stroke="#A3242A" stroke-width="2" stroke-dasharray="5 4"/>
      <circle cx="{cx}" cy="{top}" r="4" fill="#A3242A"/>
    </svg>'''


def add_material_slides(add, table, color):
    data = json.loads((Path(__file__).resolve().parent.parent / 'assets/material_pull.json').read_text())
    solid = data['solid_comparison']
    cards = []
    for name, label, pad_mm, decimals in [('all_tpu', 'All-TPU finger', 12, 2), ('pla_tpu', 'PLA-backed finger', 6, 3)]:
        r = solid[name]
        travel = r['motion_from_initial_gap_mm']
        resistance = r['pair_pull_resistance_at_1mm_N']
        cards.append(f'''<div style="width:47%;text-align:center">
          <h3>{label}</h3>{solid_finger(pad_mm, color)}
          <div style="font-size:58px;font-weight:600;color:{color['kw']}">{travel:.{decimals}f} mm</div>
          <p>jaw travel to reach 3 N</p><p class="small" style="margin-top:14px">{resistance:.2f} N resistance after a 1 mm pull</p>
        </div>''')
    ratio = solid['all_tpu']['motion_from_initial_gap_mm'] / solid['pla_tpu']['motion_from_initial_gap_mm']
    add('material-backbone', f'''<h2>A <span class="kw">PLA backbone</span> reduces jaw travel</h2>
      <p class="body" style="margin-top:20px">Two 80 mm straight fingers grip a guided cylinder at midspan. One finger is shown per design.</p>
      <div class="main"><div class="row" style="justify-content:space-around;align-items:end">{''.join(cards)}</div>
      <p style="text-align:center;margin-top:46px">The all-TPU finger needed <b style="color:{color['kw']}">{ratio:.0f}×</b> as much travel for a similar pull resistance.</p></div>
      <p class="small">Dec 13 · 2D simulation with a bonded interface and friction coefficient 0.5. Jaw spacing is fixed during the pull.</p>''')

    poses = data['perforation_comparison']
    labels = ['Over a hole', 'Shifted 4 mm', 'Smaller cylinder']
    head = ['TPU face'] + [contact_detail(p['diameter_mm'], p['height_mm'], color)
            + f'<br>{label}<br><span style="font-weight:400">Ø{p["diameter_mm"]} · height {p["height_mm"]} mm</span>'
            for p, label in zip(poses, labels, strict=True)]
    rows = []
    for key, label in [('solid', 'Solid'), ('round4', 'Ø4 mm round holes'), ('oval4x7', '4 × 7 mm oval holes')]:
        values = [(f'{p["resistance_N"][key]:.2f}', color['ink']) for p in poses]
        rows.append(([(label, color['ink']), *values], False))
    rise = poses[0]['resistance_N']['oval4x7'] / poses[0]['resistance_N']['solid'] - 1
    add('material-holes', f'''<h2>A <span class="kw">4 mm shift</span> changes whether holes help</h2>
      <p class="body" style="margin-top:20px">Each jaw has 6 mm of TPU on 6 mm of PLA. Diagrams show the starting contact on the oval-hole design.</p>
      <div class="main"><p style="text-align:center;font-weight:600">Pull resistance of both jaws after 1 mm of cylinder motion (N)</p>
      <div style="margin-top:-36px">{table(head, rows, [400,335,335,335])}</div>
      <p style="text-align:center;margin-top:34px">The oval pad gained <b style="color:{color['kw']}">{rise:.0%}</b> over solid at a hole center. A 4 mm shift erased the gain.</p></div>
      <p class="small">16 designs screened · 6 designs checked with nonlinear contact · 3 N initial force per jaw · finer contact mesh changed the nine values by &lt;0.017 N.</p>''')
