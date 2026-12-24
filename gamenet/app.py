"""GameNet Doctor desktop interface. All widget updates run on the UI thread."""
import sys
import json
import time
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from dataclasses import asdict
from collections import deque
from .core import Sample, summarize, now, write_csv_report
from .network import IcmpProbe, resolve
from .audio import monitor
from . import __version__

BG="#10141e"; PANEL="#1a2130"; TEXT="#edf2fa"; MUTED="#a3b2c7"
GREEN="#69e4b0"; BLUE="#79aaff"; RED="#ff8585"; GRID="#303b4b"

class Run:
    def __init__(self):
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.data = {}
        self.address = {}
        self.audio = ({}, [], "")
        self.audio_done = False

def probe_loop(run, target):
    try:
        ip = resolve(target)
        with run.lock:
            run.address[target] = ip
        with IcmpProbe() as probe:
            while not run.stop.is_set():
                started = time.monotonic()
                sample = probe.ping(ip)
                with run.lock:
                    run.data[target].append(sample)
                run.stop.wait(max(0, 1.0 - (time.monotonic()-started)))
    except Exception as exc:
        with run.lock:
            run.data[target].append(Sample(now(), "error", detail=str(exc)))

class App:
    def __init__(self, root):
        self.root = root
        self.net_run = Run()
        self.audio_run = Run()
        root.title(f"GameNet Doctor • v{__version__}")
        root.geometry("1050x780")
        root.minsize(820, 650)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)
        style=ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background=BG, foreground=TEXT)
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(22,12), background=PANEL, foreground=MUTED)
        style.map("TNotebook.Tab", background=[("selected", "#294659")], foreground=[("selected", TEXT)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT,
                        rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#293346", foreground=TEXT, padding=7)
        style.map("Treeview", background=[("selected", "#334d68")])
        style.configure("TEntry", fieldbackground=PANEL, foreground=TEXT, insertcolor=TEXT, padding=7)
        style.configure("TButton", background="#314157", foreground=TEXT, padding=(14,8), borderwidth=0)
        style.map("TButton", background=[("active", "#405575")])
        style.configure("Accent.TButton", background="#215e50", foreground="#e5fff6")
        style.map("Accent.TButton", background=[("active", "#287961")])
        header=tk.Frame(root,bg=BG); header.pack(fill="x",padx=26,pady=(20,12))
        tk.Label(header,text="GAMENET",font=("Segoe UI",20,"bold"),bg=BG,fg=GREEN).pack(side="left")
        tk.Label(header,text="DOCTOR",font=("Segoe UI",20,"bold"),bg=BG,fg=TEXT).pack(side="left",padx=(6,0))
        ttk.Button(header,text="Exportar CSV",command=self.export_csv).pack(side="right")
        ttk.Button(header,text="Exportar JSON",command=self.export).pack(side="right",padx=(0,8))
        tk.Label(header,text="v"+__version__,bg=BG,fg=MUTED,font=("Segoe UI",10)).pack(side="right",padx=15)
        self.tabs=ttk.Notebook(root); self.tabs.pack(fill="both",expand=True,padx=26,pady=(0,10))
        self.net=tk.Frame(self.tabs,bg=BG); self.audio=tk.Frame(self.tabs,bg=BG)
        self.tabs.add(self.net,text="Rede"); self.tabs.add(self.audio,text="Áudio")
        self.build_net(); self.build_audio()
        tk.Label(root,text="Local e somente leitura  •  Sem telemetria, sem alterações no Windows",
                 bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=26,pady=(0,10))
        self.refresh()

    def label(self,parent,text,**kw):
        return tk.Label(parent,text=text,bg=kw.pop("bg",BG),fg=kw.pop("fg",TEXT),
                        font=kw.pop("font",("Segoe UI",10)),**kw)

    def build_net(self):
        self.label(self.net,"Diagnóstico de conexão",font=("Segoe UI",19,"bold")).pack(anchor="w",pady=(16,4))
        self.label(self.net,"Compare a latência do roteador com um destino externo.",fg=MUTED).pack(anchor="w")
        bar=tk.Frame(self.net,bg=BG); bar.pack(fill="x",pady=15)
        self.label(bar,"Destino IPv4").grid(row=0,column=0,sticky="w")
        self.target=tk.StringVar(value="1.1.1.1")
        self.dest_entry=ttk.Entry(bar,textvariable=self.target,width=22); self.dest_entry.grid(row=1,column=0,sticky="ew",padx=(0,12))
        self.label(bar,"Roteador / segundo destino (opcional)").grid(row=0,column=1,sticky="w")
        self.router=tk.StringVar()
        self.router_entry=ttk.Entry(bar,textvariable=self.router,width=29); self.router_entry.grid(row=1,column=1,sticky="ew",padx=(0,12))
        self.net_button=ttk.Button(bar,text="Iniciar teste",style="Accent.TButton",command=self.toggle_net)
        self.net_button.grid(row=1,column=2,sticky="e")
        bar.columnconfigure(0,weight=1); bar.columnconfigure(1,weight=1)
        self.cards=[]
        cards=tk.Frame(self.net,bg=BG); cards.pack(fill="x")
        for i,title in enumerate(("PING ATUAL","MÉDIA","PERDA DE PACOTES","JITTER","PICO")):
            frame=tk.Frame(cards,bg=PANEL,padx=13,pady=14)
            frame.grid(row=0,column=i,sticky="nsew",padx=(0,7) if i<4 else 0)
            cards.columnconfigure(i,weight=1)
            self.label(frame,title,bg=PANEL,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w")
            value=self.label(frame,"—",bg=PANEL,fg=GREEN,font=("Segoe UI",19,"bold"))
            value.pack(anchor="w",pady=(5,0)); self.cards.append(value)
        self.canvas=tk.Canvas(self.net,bg=PANEL,highlightthickness=0,height=225)
        self.canvas.pack(fill="both",expand=True,pady=(14,8))
        self.net_status=self.label(self.net,"Aguardando início do teste.",fg=MUTED,anchor="w",justify="left",wraplength=770)
        self.net_status.pack(fill="x",pady=5)
        self.label(self.net,"Janela: até 120 medições por destino. ICMP não é o ping exato do jogo.",fg=MUTED,
                   font=("Segoe UI",9)).pack(anchor="w",pady=(0,8))

    def build_audio(self):
        self.label(self.audio,"Monitor de áudio",font=("Segoe UI",19,"bold")).pack(anchor="w",pady=(16,4))
        self.label(self.audio,"Identifique quais processos emitiram som no dispositivo de saída padrão.",fg=MUTED).pack(anchor="w")
        bar=tk.Frame(self.audio,bg=BG); bar.pack(fill="x",pady=12)
        self.audio_button=ttk.Button(bar,text="Iniciar monitor",style="Accent.TButton",command=self.toggle_audio); self.audio_button.pack(side="left")
        self.audio_status=self.label(bar,"Aguardando início.",fg=MUTED,anchor="w",justify="left",wraplength=550)
        self.audio_status.pack(side="left",padx=15,fill="x",expand=True)
        self.label(self.audio,"Sessões de áudio agora",font=("Segoe UI",12,"bold")).pack(anchor="w",pady=(2,5))
        self.live=self.tree(self.audio,("process","pid","peak"),("Processo","PID","Pico"),(380,100,140),5)
        self.label(self.audio,"Histórico de atividade",font=("Segoe UI",12,"bold")).pack(anchor="w",pady=(12,5))
        self.events=self.tree(self.audio,("time","process","pid","peak"),("Horário local","Processo","PID","Pico"),(260,300,90,90),7,True)
        self.label(self.audio,"Picos acima de 2% • até 1.000 eventos • não grava nem reproduz áudio",fg=MUTED,
                   font=("Segoe UI",9)).pack(anchor="w",pady=8)

    def tree(self,parent,cols,heads,widths,height,expand=False):
        frame=tk.Frame(parent,bg=BG); frame.pack(fill="both",expand=expand)
        tree=ttk.Treeview(frame,columns=cols,show="headings",height=height)
        for c,h,w in zip(cols,heads,widths):
            tree.heading(c,text=h); tree.column(c,width=w,minwidth=60,anchor="w")
        scroll=ttk.Scrollbar(frame,orient="vertical",command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y"); tree.pack(side="left",fill="both",expand=True)
        tree.tag_configure("active",foreground=GREEN)
        return tree

    def toggle_net(self):
        if self.net_button.cget("text")=="Parar teste":
            self.net_run.stop.set()
            self.net_button.configure(text="Iniciar teste")
            for entry in (self.dest_entry,self.router_entry): entry.configure(state="normal")
            return
        targets=list(dict.fromkeys(t.strip() for t in (self.target.get(),self.router.get()) if t.strip()))
        if not self.target.get().strip():
            messagebox.showwarning("GameNet Doctor","Informe o destino IPv4 principal."); return
        if sys.platform!="win32":
            messagebox.showinfo("GameNet Doctor","A medição ICMP requer Windows."); return
        run=Run(); self.net_run=run
        run.data={t:deque(maxlen=120) for t in targets}
        for entry in (self.dest_entry,self.router_entry): entry.configure(state="disabled")
        self.net_button.configure(text="Parar teste")
        for t in targets:
            threading.Thread(target=probe_loop,args=(run,t),daemon=True).start()

    def toggle_audio(self):
        if self.audio_button.cget("text")=="Parar monitor":
            self.audio_run.stop.set(); self.audio_button.configure(text="Iniciar monitor")
            return
        if sys.platform!="win32":
            messagebox.showinfo("GameNet Doctor","O monitor de áudio requer Windows."); return
        run=Run(); self.audio_run=run
        def publish(readings,events,error):
            with run.lock:
                run.audio=(dict(readings),list(events),error)
        def worker():
            monitor(run.stop,publish)
            with run.lock: run.audio_done=True
        self.audio_button.configure(text="Parar monitor")
        threading.Thread(target=worker,daemon=True).start()

    def snapshot(self):
        run=self.net_run
        with run.lock:
            net={t:list(samples) for t,samples in run.data.items()}; ips=dict(run.address)
        run=self.audio_run
        with run.lock:
            audio=run.audio; done=run.audio_done
        return net,ips,audio,done

    def refresh(self):
        net,ips,(live,events,error),done=self.snapshot()
        primary=next(iter(net.values()),[])
        stats=summarize(primary)
        for widget,k in zip(self.cards,("latest","mean","loss","jitter","max")):
            v=stats[k]; widget.configure(text="—" if v is None else f"{v:.1f}"+("%" if k=="loss" else " ms"))
        self.draw(net)
        status=[]
        for target,samples in net.items():
            if not samples: status.append(f"{target}: resolvendo / aguardando")
            else:
                s=samples[-1]; st=summarize(samples)
                loss="—" if st["loss"] is None else f'{st["loss"]:.1f}%'
                status.append(f"{target} ({ips.get(target,'—')}): "+(f"{s.ms:.0f} ms" if s.status=="ok" else f"{s.status}: {s.detail}")+f" | perda {loss} | {st['count']} amostras")
        self.net_status.configure(text="\n".join(status) if status else "Aguardando início do teste.")
        if self.net_run.stop.is_set() and status:
            self.net_status.configure(text="Teste pausado.\n"+"\n".join(status))
        if done and self.audio_button.cget("text")=="Parar monitor":
            self.audio_button.configure(text="Iniciar monitor")
        running=self.audio_button.cget("text")=="Parar monitor"
        self.audio_status.configure(text=error[:300] if error else ("Monitorando…" if running else "Monitor parado."))
        live_rows=[((name,pid,f"{peak*100:.1f}%"),"active" if peak>=.02 else "") for pid,(name,peak) in sorted(live.items(),key=lambda item:-item[1][1])]
        self.update_rows(self.live,live_rows if running else [])
        self.update_rows(self.events,[((e["time"],e["process"],e["pid"],f'{e["peak"]*100:.1f}%'),"") for e in reversed(events)])
        self.root.after(350,self.refresh)

    @staticmethod
    def update_rows(tree,rows):
        # Retain scroll position and avoid rebuilding unchanged rows.
        if getattr(tree,"last_rows",None)==rows: return
        tree.last_rows=rows
        pos=tree.yview()
        tree.delete(*tree.get_children())
        for values,tag in rows: tree.insert("","end",values=values,tags=(tag,))
        if pos: tree.yview_moveto(pos[0])

    def draw(self,net):
        c=self.canvas; c.delete("all")
        w=max(c.winfo_width(),150); h=max(c.winfo_height(),140)
        left,right,top,bottom=52,w-17,48,h-29
        vals=[s.ms for samples in net.values() for s in samples if s.ms is not None]
        scale=max(20, max(vals,default=20)*1.12)
        c.create_text(14,16,text="LATÊNCIA  /  ms",fill=TEXT,anchor="w",font=("Segoe UI",10,"bold"))
        if not vals:
            c.create_text(w/2,h/2,text="Os resultados reais aparecem ao iniciar o teste",fill=MUTED,width=w-35)
        for i in range(5):
            y=bottom-(bottom-top)*i/4
            c.create_line(left,y,right,y,fill=GRID)
            c.create_text(left-7,y,text=f"{scale*i/4:.0f}",anchor="e",fill=MUTED)
        for idx,(target,samples) in enumerate(net.items()):
            color=(GREEN,BLUE)[idx%2]
            c.create_text(left+idx*(right-left)/2,33,text=target,fill=color,anchor="w",width=max(80,(right-left)/2-10))
            prev=None
            for i,s in enumerate(samples):
                x=right-(len(samples)-1-i)*(right-left)/119
                if s.ms is not None:
                    y=bottom-s.ms/scale*(bottom-top)
                    if prev: c.create_line(*prev,x,y,width=2,fill=color)
                    c.create_oval(x-2,y-2,x+2,y+2,fill=color,outline="")
                    prev=(x,y)
                else:
                    prev=None
                    c.create_line(x,bottom-8,x,bottom,fill=RED,width=2)
        c.create_text(left,h-12,text="120 amostras",fill=MUTED,anchor="w")
        c.create_text(right,h-12,text="Mais recente",fill=MUTED,anchor="e")

    def export(self):
        net,ips,(live,events,error),_=self.snapshot()
        filename=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")],initialfile="gamenet-report.json")
        if not filename: return
        payload={"version":__version__,"created":now(),"network":{t:{"ip":ips.get(t),"stats":summarize(s),"samples":[asdict(x) for x in s]} for t,s in net.items()},"audio_events":events,"audio_error":error}
        try:
            with open(filename,"w",encoding="utf-8") as f: json.dump(payload,f,ensure_ascii=False,indent=2)
            messagebox.showinfo("GameNet Doctor","Relatório salvo. Revise os endereços IP e nomes de programas antes de compartilhar.")
        except OSError as exc: messagebox.showerror("GameNet Doctor",str(exc))

    def export_csv(self):
        net,ips,(_,events,error),_=self.snapshot()
        filename=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="gamenet-report.csv")
        if not filename: return
        try:
            with open(filename,"w",encoding="utf-8-sig",newline="") as f:
                write_csv_report(f,net,ips,events,error)
            messagebox.showinfo("GameNet Doctor","CSV salvo. Revise os endereços IP e nomes de programas antes de compartilhar.")
        except OSError as exc: messagebox.showerror("GameNet Doctor",str(exc))

    def close(self):
        self.net_run.stop.set(); self.audio_run.stop.set(); self.root.destroy()

def main():
    root=tk.Tk()
    App(root)
    root.mainloop()
