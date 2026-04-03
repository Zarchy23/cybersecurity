"""
Generate all 367 feature templates across 10 enterprise systems.
Run: python manage.py generate_templates
"""
import os, json
from django.core.management.base import BaseCommand
from systems.template_defs import ALL_SYSTEMS


def build_stats_html(stats):
    cards = []
    for label, icon, value, color in stats:
        cards.append(f'''<div class="stat-card bg-white rounded-xl shadow p-5 border-l-4 border-{color}-500">
    <div class="flex justify-between items-start"><div><p class="text-xs text-gray-500 uppercase tracking-wide">{label}</p>
    <p class="text-2xl font-bold text-gray-800 mt-1">{value}</p></div>
    <div class="bg-{color}-100 p-3 rounded-lg"><i class="fas {icon} text-{color}-600 text-xl"></i></div></div></div>''')
    return '\n'.join(cards)


def build_table_html(name, cols):
    ths = ''.join(f'<th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{c}</th>' for c in cols)
    tds = ''.join(f'<td class="px-4 py-3 text-sm text-gray-700">Sample</td>' for _ in cols)
    rows = (f'<tr class="table-row border-b border-gray-100">{tds}</tr>\n' * 5)
    return f'''<div class="bg-white rounded-xl shadow mb-6">
<div class="p-4 border-b flex justify-between items-center">
<h3 class="font-semibold text-gray-800">{name}</h3>
<div class="flex gap-2"><input type="text" placeholder="Search..." class="border rounded-lg px-3 py-1.5 text-sm w-48">
<button onclick="showToast('Refreshed')" class="bg-gray-100 px-3 py-1.5 rounded-lg text-sm hover:bg-gray-200"><i class="fas fa-rotate"></i></button></div></div>
<div class="overflow-x-auto"><table class="w-full"><thead class="bg-gray-50"><tr>{ths}</tr></thead>
<tbody>{rows}</tbody></table></div>
<div class="p-3 border-t text-xs text-gray-500 flex justify-between"><span>Showing 5 of 50 entries</span>
<div class="flex gap-1"><button class="px-2 py-1 bg-gray-200 rounded">1</button><button class="px-2 py-1 hover:bg-gray-100 rounded">2</button></div></div></div>'''


def build_chart_html(name, labels, chart_type='pie'):
    cid = name.lower().replace(' ', '_').replace('(', '').replace(')', '')
    data_vals = [65, 25, 45, 30, 20, 15][:len(labels)]
    colors = ['#ef4444','#f59e0b','#10b981','#3b82f6','#8b5cf6','#ec4899'][:len(labels)]
    cfg = json.dumps({"type": "doughnut" if chart_type == 'pie' else "line",
        "data": {"labels": labels, "datasets": [{"data": data_vals, "backgroundColor": colors,
        "borderColor": colors, "borderWidth": 2, "fill": chart_type != 'pie', "tension": 0.4}]},
        "options": {"responsive": True, "plugins": {"legend": {"position": "bottom"}}}})
    return f'''<div class="bg-white rounded-xl shadow p-5 mb-6">
<h3 class="font-semibold text-gray-800 mb-4">{name}</h3>
<div style="max-height:280px"><canvas id="chart_{cid}"></canvas></div></div>
<script>new Chart(document.getElementById('chart_{cid}'),{cfg})</script>'''


def build_form_html(title):
    return f'''<div class="bg-white rounded-xl shadow p-6 mb-6">
<h3 class="font-semibold text-gray-800 mb-4"><i class="fas fa-plus-circle mr-2 text-blue-500"></i>New {title}</h3>
<div class="grid grid-cols-1 md:grid-cols-2 gap-4">
<div><label class="block text-sm font-medium text-gray-700 mb-1">Name</label>
<input type="text" class="w-full border rounded-lg px-3 py-2 text-sm" placeholder="Enter name"></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Category</label>
<select class="w-full border rounded-lg px-3 py-2 text-sm"><option>Select...</option><option>Type A</option><option>Type B</option></select></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
<textarea class="w-full border rounded-lg px-3 py-2 text-sm" rows="2" placeholder="Enter description"></textarea></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Status</label>
<select class="w-full border rounded-lg px-3 py-2 text-sm"><option>Active</option><option>Inactive</option><option>Draft</option></select></div>
</div>
<div class="mt-4 flex gap-2"><button onclick="showToast('Saved successfully')" class="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm hover:bg-blue-700"><i class="fas fa-save mr-1"></i>Save</button>
<button class="bg-gray-200 px-4 py-2 rounded-lg text-sm hover:bg-gray-300">Cancel</button></div></div>'''


def build_timeline_html(steps):
    items = ''
    for i, s in enumerate(steps):
        done = 'bg-green-500' if i < len(steps) - 1 else 'bg-blue-500 animate-pulse'
        items += f'<div class="flex items-start gap-4 mb-6"><div class="flex flex-col items-center"><div class="w-4 h-4 rounded-full {done}"></div>'
        items += '<div class="w-0.5 h-12 bg-gray-200"></div></div>' if i < len(steps)-1 else '</div>'
        items += f'<div><p class="font-medium text-gray-800">{s}</p><p class="text-xs text-gray-500">Step {i+1}</p></div></div>'
    return f'<div class="bg-white rounded-xl shadow p-6 mb-6"><h3 class="font-semibold mb-4">Timeline</h3>{items}</div>'


def generate_template(sys_info, tpl):
    name, title, icon, color, ui_type, desc, sections, stats = tpl
    stats_html = build_stats_html(stats)
    sections_html = ''
    for sec in sections:
        sname, stype = sec[0], sec[1]
        if stype == 'table':
            sections_html += build_table_html(sname, sec[2])
        elif stype.startswith('chart'):
            sections_html += build_chart_html(sname, sec[2], 'pie' if 'pie' in stype else 'line')
        elif stype == 'timeline':
            sections_html += build_timeline_html(sec[2])
        elif stype in ('log_stream', 'terminal', 'heatmap'):
            sections_html += build_table_html(sname, sec[2] if sec[2] else ['Timestamp', 'Data'])

    form_html = build_form_html(title) if ui_type in ('form', 'designer', 'wizard') else ''

    back_url = sys_info['base_url'] + '/'
    sys_name = sys_info['name']

    return f'''{{% extends "systems/base_system.html" %}}
{{% block title %}}{title} — {sys_name}{{% endblock %}}
{{% block nav_title %}}<a href="{back_url}" class="hover:text-cyan-300">{sys_name}</a> <span class="text-gray-500 mx-1">›</span> {title}{{% endblock %}}

{{% block header %}}
<div class="bg-gradient-to-r from-{color}-600 to-{color}-800 text-white">
<div class="max-w-7xl mx-auto px-4 py-6">
<div class="flex items-center justify-between">
<div><h1 class="text-2xl font-bold flex items-center gap-3"><i class="fas {icon}"></i>{title}</h1>
<p class="text-{color}-200 mt-1 text-sm">{desc}</p></div>
<div class="flex gap-2">
<button onclick="location.reload()" class="bg-white/20 hover:bg-white/30 px-3 py-2 rounded-lg text-sm"><i class="fas fa-rotate mr-1"></i>Refresh</button>
<a href="{back_url}" class="bg-white/20 hover:bg-white/30 px-3 py-2 rounded-lg text-sm"><i class="fas fa-arrow-left mr-1"></i>Back</a>
</div></div></div></div>
{{% endblock %}}

{{% block content %}}
<div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
{stats_html}
</div>
{form_html}
{sections_html}
{{% endblock %}}

{{% block extra_js %}}
document.querySelectorAll('.table-row').forEach(r=>{{r.addEventListener('click',()=>{{r.classList.toggle('bg-blue-50')}});}});
{{% endblock %}}
'''


class Command(BaseCommand):
    help = 'Generate all 367 enterprise system feature templates'

    def handle(self, *args, **options):
        base = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'templates', 'systems')
        total = 0
        for sys_key, sys_info in ALL_SYSTEMS.items():
            sys_dir = os.path.join(base, sys_key)
            os.makedirs(sys_dir, exist_ok=True)
            for tpl in sys_info['templates']:
                fname = tpl[0] + '.html'
                fpath = os.path.join(sys_dir, fname)
                content = generate_template(sys_info, tpl)
                with open(fpath, 'w', encoding='utf-8') as f:
                    f.write(content)
                total += 1
            self.stdout.write(f"  ✓ {sys_info['name']}: {len(sys_info['templates'])} templates")
        self.stdout.write(self.style.SUCCESS(f'\nGenerated {total} templates successfully!'))
