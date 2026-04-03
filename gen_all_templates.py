"""
Standalone script to generate all 367 HTML templates.
Run: python gen_all_templates.py
"""
import os, json, random, sys

# Merge data from both parts
from gen_part1_data import S as S1
from gen_part2_data import S as S2
ALL = {**S1, **S2}

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates', 'systems')
random.seed(42)


def table_cols(title):
    kw = title.lower()
    if any(w in kw for w in ['log','audit','history','stream','timeline']):
        return ['Timestamp','Source','Event Type','Severity','Message','Details']
    if any(w in kw for w in ['user','employee','staff','agent','doctor','patient','student','candidate','team']):
        return ['Name','Email','Role','Department','Status','Last Active','Actions']
    if any(w in kw for w in ['alert','detection','monitor','anomaly','fraud','abuse']):
        return ['Time','Source','Type','Severity','Description','Status','Actions']
    if any(w in kw for w in ['config','setting','rule','policy','routing','schedule','threshold']):
        return ['Name','Type','Value','Modified By','Updated','Status','Actions']
    if any(w in kw for w in ['report','analytics','metric','compliance','survey']):
        return ['Report','Period','Generated','Score','Format','Size','Actions']
    if any(w in kw for w in ['integration','api','webhook','gateway','connector']):
        return ['Name','Endpoint','Method','Last Called','Success Rate','Status','Actions']
    if any(w in kw for w in ['payment','transaction','billing','wallet','money','invoice']):
        return ['ID','Date','Amount','Type','From/To','Status','Actions']
    if any(w in kw for w in ['course','quiz','exam','certificate','badge','curriculum']):
        return ['Name','Category','Duration','Enrolled','Rating','Status','Actions']
    if any(w in kw for w in ['job','resume','application','interview','offer','hiring']):
        return ['Title','Company','Location','Type','Salary','Posted','Actions']
    if any(w in kw for w in ['call','extension','sip','trunk','voicemail','ivr','pbx']):
        return ['Extension','Name','Type','Status','Duration','Time','Actions']
    if any(w in kw for w in ['camera','face','attendance','checkin','biometric','enrollment']):
        return ['Employee','Department','Date','Check In','Check Out','Status','Actions']
    if any(w in kw for w in ['lab','challenge','vm','ctf','exploit','pentest','attack']):
        return ['Name','Category','Difficulty','Points','Completions','Status','Actions']
    return ['ID','Name','Category','Status','Created','Updated','Actions']


def stats_html(title, color):
    random.seed(hash(title) % 2**32)
    items = [
        ('Total Items','fa-database',str(random.randint(50,9999)),color),
        ('Active','fa-check-circle',str(random.randint(10,999)),'green'),
        ('Success Rate','fa-chart-line',f'{random.randint(75,99)}%','blue'),
        ('Pending','fa-clock',str(random.randint(1,50)),'orange'),
    ]
    h = ''
    for label, ic, val, c in items:
        h += f'''<div class="stat-card bg-white rounded-xl shadow p-5 border-l-4 border-{c}-500">
<div class="flex justify-between items-start"><div>
<p class="text-xs text-gray-500 uppercase tracking-wide">{label}</p>
<p class="text-2xl font-bold text-gray-800 mt-1">{val}</p></div>
<div class="bg-{c}-100 p-3 rounded-lg"><i class="fas {ic} text-{c}-600 text-xl"></i></div>
</div></div>\n'''
    return h


def table_html(title, cols):
    ths = ''.join(f'<th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">{c}</th>' for c in cols)
    names = ['Alpha Corp','Bravo Unit','Charlie Team','Delta Ops','Echo Group','Foxtrot Div','Golf Sec','Hotel Net']
    statuses = [
        '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">Active</span>',
        '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">Pending</span>',
        '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">Critical</span>',
        '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">In Progress</span>',
        '<span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">Closed</span>',
    ]
    rows = ''
    for i in range(8):
        tds = ''
        for c in cols:
            cl = c.lower()
            if cl in ('id','#'): tds += f'<td class="px-4 py-3 text-sm font-mono text-gray-600">#{1000+i}</td>'
            elif cl == 'name' or cl == 'title': tds += f'<td class="px-4 py-3 text-sm font-medium text-gray-900">{names[i]}</td>'
            elif cl == 'status': tds += f'<td class="px-4 py-3 text-sm">{statuses[i%5]}</td>'
            elif cl == 'severity': tds += f'<td class="px-4 py-3 text-sm">{statuses[(i+2)%5]}</td>'
            elif cl == 'actions': tds += '<td class="px-4 py-3 text-sm"><button class="text-blue-600 hover:text-blue-800 mr-2"><i class="fas fa-pen text-xs"></i></button><button class="text-red-500 hover:text-red-700"><i class="fas fa-trash text-xs"></i></button></td>'
            else: tds += f'<td class="px-4 py-3 text-sm text-gray-600">Sample-{i+1}</td>'
        rows += f'<tr class="table-row border-b border-gray-100 hover:bg-gray-50 cursor-pointer transition">{tds}</tr>\n'
    return f'''<div class="bg-white rounded-xl shadow mb-6">
<div class="p-4 border-b flex justify-between items-center flex-wrap gap-2">
<h3 class="font-semibold text-gray-800"><i class="fas fa-table mr-2 text-gray-400"></i>{title}</h3>
<div class="flex gap-2">
<input type="text" placeholder="Search..." class="border rounded-lg px-3 py-1.5 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none w-48" onkeyup="filterTable(this)">
<button onclick="showToast('Data exported')" class="bg-gray-100 px-3 py-1.5 rounded-lg text-sm hover:bg-gray-200 transition"><i class="fas fa-download"></i></button>
<button onclick="location.reload()" class="bg-gray-100 px-3 py-1.5 rounded-lg text-sm hover:bg-gray-200 transition"><i class="fas fa-rotate"></i></button></div></div>
<div class="overflow-x-auto"><table class="w-full" id="dataTable"><thead class="bg-gray-50"><tr>{ths}</tr></thead><tbody>{rows}</tbody></table></div>
<div class="p-3 border-t text-xs text-gray-500 flex justify-between items-center"><span>Showing 8 entries</span>
<div class="flex gap-1"><button class="px-3 py-1 bg-blue-600 text-white rounded text-xs">1</button><button class="px-3 py-1 bg-gray-100 rounded text-xs hover:bg-gray-200">2</button><button class="px-3 py-1 bg-gray-100 rounded text-xs hover:bg-gray-200">3</button></div></div></div>
<script>function filterTable(el){{const v=el.value.toLowerCase();document.querySelectorAll('#dataTable tbody tr').forEach(r=>{{r.style.display=r.textContent.toLowerCase().includes(v)?'':'none'}});}}</script>'''


def chart_html(cid):
    random.seed(hash(cid) % 2**32)
    d1 = [random.randint(20,95) for _ in range(7)]
    d2 = [random.randint(20,95) for _ in range(7)]
    p = [random.randint(15,65) for _ in range(4)]
    c1 = json.dumps({"type":"line","data":{"labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],"datasets":[{"label":"This Week","data":d1,"borderColor":"#3b82f6","backgroundColor":"rgba(59,130,246,0.1)","fill":True,"tension":0.4},{"label":"Last Week","data":d2,"borderColor":"#9ca3af","backgroundColor":"transparent","borderDash":[5,5],"tension":0.4}]},"options":{"responsive":True,"plugins":{"legend":{"position":"bottom"}},"scales":{"y":{"beginAtZero":True}}}})
    c2 = json.dumps({"type":"doughnut","data":{"labels":["Category A","Category B","Category C","Category D"],"datasets":[{"data":p,"backgroundColor":["#3b82f6","#10b981","#f59e0b","#ef4444"]}]},"options":{"responsive":True,"plugins":{"legend":{"position":"bottom"}}}})
    return f'''<div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
<div class="bg-white rounded-xl shadow p-5"><h3 class="font-semibold text-gray-800 mb-4"><i class="fas fa-chart-line mr-2 text-blue-500"></i>Trend Analysis</h3>
<canvas id="lc_{cid}" height="200"></canvas></div>
<div class="bg-white rounded-xl shadow p-5"><h3 class="font-semibold text-gray-800 mb-4"><i class="fas fa-chart-pie mr-2 text-green-500"></i>Distribution</h3>
<canvas id="pc_{cid}" height="200"></canvas></div></div>
<script>new Chart(document.getElementById('lc_{cid}'),{c1});new Chart(document.getElementById('pc_{cid}'),{c2});</script>'''


def form_html(title):
    return f'''<div class="bg-white rounded-xl shadow p-6 mb-6">
<h3 class="font-semibold text-gray-800 mb-4"><i class="fas fa-plus-circle mr-2 text-blue-500"></i>Configure {title}</h3>
<div class="grid grid-cols-1 md:grid-cols-2 gap-4">
<div><label class="block text-sm font-medium text-gray-700 mb-1">Name / Title</label>
<input type="text" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none" placeholder="Enter name"></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Category</label>
<select class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none"><option>Select...</option><option>Type A</option><option>Type B</option><option>Type C</option></select></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
<textarea class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none" rows="3" placeholder="Enter description..."></textarea></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Priority</label>
<select class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none"><option>Normal</option><option>High</option><option>Critical</option></select></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Status</label>
<div class="flex gap-4 mt-1"><label class="flex items-center gap-2 text-sm"><input type="radio" name="status" checked class="text-blue-600"> Active</label>
<label class="flex items-center gap-2 text-sm"><input type="radio" name="status" class="text-blue-600"> Disabled</label></div></div>
<div><label class="block text-sm font-medium text-gray-700 mb-1">Tags</label>
<input type="text" class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:ring-2 focus:ring-blue-300 focus:outline-none" placeholder="Comma-separated tags"></div></div>
<div class="mt-5 flex gap-2 border-t pt-4">
<button onclick="showToast('Saved successfully!')" class="bg-blue-600 text-white px-5 py-2 rounded-lg text-sm hover:bg-blue-700 transition"><i class="fas fa-save mr-1"></i> Save</button>
<button onclick="showToast('Applied','info')" class="bg-green-600 text-white px-5 py-2 rounded-lg text-sm hover:bg-green-700 transition"><i class="fas fa-check mr-1"></i> Apply</button>
<button class="bg-gray-200 px-5 py-2 rounded-lg text-sm hover:bg-gray-300 transition">Cancel</button></div></div>'''


def monitor_html(title):
    random.seed(hash(title) % 2**32)
    return f'''<div class="bg-white rounded-xl shadow p-6 mb-6">
<div class="flex items-center justify-between mb-4">
<h3 class="font-semibold text-gray-800"><i class="fas fa-broadcast-tower mr-2 text-green-500 animate-pulse"></i>Live Monitor</h3>
<span class="text-xs bg-green-100 text-green-700 px-2 py-1 rounded-full font-medium"><i class="fas fa-circle text-[8px] mr-1 animate-pulse"></i>Live</span></div>
<div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
<div class="text-center p-3 bg-blue-50 rounded-lg"><p class="text-2xl font-bold text-blue-700">{random.randint(50,999)}</p><p class="text-xs text-gray-500">Events/min</p></div>
<div class="text-center p-3 bg-green-50 rounded-lg"><p class="text-2xl font-bold text-green-700">{random.randint(95,100)}%</p><p class="text-xs text-gray-500">Uptime</p></div>
<div class="text-center p-3 bg-orange-50 rounded-lg"><p class="text-2xl font-bold text-orange-700">{random.randint(1,20)}ms</p><p class="text-xs text-gray-500">Latency</p></div>
<div class="text-center p-3 bg-red-50 rounded-lg"><p class="text-2xl font-bold text-red-700">{random.randint(0,5)}</p><p class="text-xs text-gray-500">Errors</p></div></div>
<div class="bg-gray-900 rounded-lg p-4 font-mono text-xs text-green-400 h-48 overflow-y-auto" id="liveLog">
<p>[--:--:--] System initialized - monitoring active</p>
<p>[--:--:--] All endpoints connected</p>
<p>[--:--:--] Health check passed</p>
<p>[--:--:--] Processing event batch</p>
<p>[--:--:--] No anomalies detected</p></div>
<script>setInterval(()=>{{const l=document.getElementById('liveLog');if(l){{const t=new Date().toLocaleTimeString();l.innerHTML+='<p>['+t+'] Event processed - status OK</p>';l.scrollTop=l.scrollHeight;}}}},4000);</script></div>'''


def detail_html(title):
    return f'''<div class="bg-white rounded-xl shadow p-6 mb-6">
<div class="flex items-start justify-between mb-6">
<div><h3 class="text-lg font-semibold text-gray-800">{title}</h3>
<p class="text-sm text-gray-500 mt-1">Detailed view and configuration</p></div>
<div class="flex gap-2"><button onclick="showToast('Saved')" class="bg-blue-600 text-white px-3 py-1.5 rounded-lg text-sm hover:bg-blue-700 transition"><i class="fas fa-save mr-1"></i>Save</button>
<button class="bg-gray-200 px-3 py-1.5 rounded-lg text-sm hover:bg-gray-300 transition"><i class="fas fa-print mr-1"></i>Print</button></div></div>
<div class="grid grid-cols-1 md:grid-cols-3 gap-6">
<div class="md:col-span-2 space-y-4">
<div class="border rounded-lg p-4"><h4 class="font-medium text-gray-700 mb-3">Overview</h4>
<div class="grid grid-cols-2 gap-3 text-sm">
<div><span class="text-gray-500">Status:</span> <span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">Active</span></div>
<div><span class="text-gray-500">Created:</span> 2025-03-15 09:30</div>
<div><span class="text-gray-500">Updated:</span> 2025-04-01 14:22</div>
<div><span class="text-gray-500">Owner:</span> Admin</div></div></div>
<div class="border rounded-lg p-4"><h4 class="font-medium text-gray-700 mb-3">Description</h4>
<p class="text-sm text-gray-600">This is the detailed view for {title}. It provides comprehensive information, configuration options, and management capabilities for this feature.</p></div>
<div class="border rounded-lg p-4"><h4 class="font-medium text-gray-700 mb-3">Activity Timeline</h4>
<div class="space-y-3">
<div class="flex gap-3"><div class="w-2 h-2 rounded-full bg-green-500 mt-2"></div><div><p class="text-sm font-medium">Configuration updated</p><p class="text-xs text-gray-500">2 hours ago by Admin</p></div></div>
<div class="flex gap-3"><div class="w-2 h-2 rounded-full bg-blue-500 mt-2"></div><div><p class="text-sm font-medium">Status changed to Active</p><p class="text-xs text-gray-500">1 day ago by System</p></div></div>
<div class="flex gap-3"><div class="w-2 h-2 rounded-full bg-gray-400 mt-2"></div><div><p class="text-sm font-medium">Initial setup completed</p><p class="text-xs text-gray-500">3 days ago by Admin</p></div></div></div></div></div>
<div class="space-y-4">
<div class="border rounded-lg p-4"><h4 class="font-medium text-gray-700 mb-3">Quick Actions</h4>
<div class="space-y-2">
<button onclick="showToast('Action executed')" class="w-full text-left px-3 py-2 text-sm rounded-lg hover:bg-blue-50 transition flex items-center gap-2"><i class="fas fa-play text-blue-500 w-4"></i> Execute</button>
<button onclick="showToast('Exported')" class="w-full text-left px-3 py-2 text-sm rounded-lg hover:bg-green-50 transition flex items-center gap-2"><i class="fas fa-download text-green-500 w-4"></i> Export</button>
<button onclick="showToast('Duplicated')" class="w-full text-left px-3 py-2 text-sm rounded-lg hover:bg-purple-50 transition flex items-center gap-2"><i class="fas fa-copy text-purple-500 w-4"></i> Duplicate</button>
<button class="w-full text-left px-3 py-2 text-sm rounded-lg hover:bg-red-50 transition flex items-center gap-2 text-red-600"><i class="fas fa-trash w-4"></i> Delete</button></div></div>
<div class="border rounded-lg p-4"><h4 class="font-medium text-gray-700 mb-3">Metadata</h4>
<div class="space-y-2 text-xs text-gray-500">
<div class="flex justify-between"><span>ID</span><span class="font-mono">#10042</span></div>
<div class="flex justify-between"><span>Version</span><span>2.1</span></div>
<div class="flex justify-between"><span>Region</span><span>US-East</span></div></div></div></div></div></div>'''


def gen_template(sys_name, base_url, fname, title, icon, color, ui_type):
    back = base_url + '/'
    st = stats_html(title, color)
    cols = table_cols(title)
    tbl = table_html(title, cols)
    ch = chart_html(fname) if ui_type in ('D','A') else ''
    fm = form_html(title) if ui_type == 'F' else ''
    mo = monitor_html(title) if ui_type == 'M' else ''
    de = detail_html(title) if ui_type == 'V' else ''

    return f'''{{% extends "systems/base_system.html" %}}
{{% block title %}}{title} - {sys_name}{{% endblock %}}
{{% block nav_title %}}<a href="{back}" class="hover:text-cyan-300">{sys_name}</a> <span class="text-gray-500 mx-1">&rsaquo;</span> {title}{{% endblock %}}

{{% block header %}}
<div class="bg-gradient-to-r from-{color}-600 to-{color}-800 text-white">
<div class="max-w-7xl mx-auto px-4 py-6">
<div class="flex items-center justify-between flex-wrap gap-3">
<div><h1 class="text-2xl font-bold flex items-center gap-3"><i class="fas {icon}"></i> {title}</h1>
<p class="text-{color}-200 mt-1 text-sm">{sys_name} &mdash; Feature Management Interface</p></div>
<div class="flex gap-2">
<button onclick="location.reload()" class="bg-white/20 hover:bg-white/30 px-3 py-2 rounded-lg text-sm transition"><i class="fas fa-rotate mr-1"></i> Refresh</button>
<a href="{back}" class="bg-white/20 hover:bg-white/30 px-3 py-2 rounded-lg text-sm transition"><i class="fas fa-arrow-left mr-1"></i> Back</a>
</div></div></div></div>
{{% endblock %}}

{{% block content %}}
<div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">{st}</div>
{fm}{mo}{de}{tbl}{ch}
{{% endblock %}}

{{% block extra_js %}}
document.querySelectorAll('.table-row').forEach(r=>{{r.addEventListener('click',()=>{{r.classList.toggle('bg-blue-50')}});}});
{{% endblock %}}
'''


def main():
    total = 0
    for sys_key, (sys_name, base_url, sys_icon, sys_color, templates) in ALL.items():
        sys_dir = os.path.join(BASE_DIR, sys_key)
        os.makedirs(sys_dir, exist_ok=True)
        for tpl in templates:
            fname, title, icon, color, ui_type = tpl
            content = gen_template(sys_name, base_url, fname, title, icon, color, ui_type)
            fpath = os.path.join(sys_dir, fname + '.html')
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            total += 1
        print(f'  OK {sys_name}: {len(templates)} templates')
    print(f'\n  Total: {total} templates generated!')


if __name__ == '__main__':
    main()
