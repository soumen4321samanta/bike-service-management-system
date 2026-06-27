import tkinter as tk
from tkinter import messagebox
import database

database.init_db()

BG="#1e1e2e"
PANEL="#2a2a3d"
ACCENT="#f97316"
TEXT="#e2e8f0"
MUTED="#94a3b8"
ENTRY_BG="#16213e"
SUCCESS="#22c55e"
DANGER="#ef4444"

#______Default Username & Password_______--
from config import ADMIN_USERNAME,ADMIN_PASSWORD

class LoginApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Login ---- Bike Service System")
        self.geometry("420x520")
        self.resizable(False,False)
        self.configure(bg=BG)

        self._build_ui()
    
    def _build_ui(self):

        #_____Logo____
        tk.Label(self,text="🔧",font=("Arial",48),
                 bg=BG,fg=ACCENT).pack(pady=(40,5))
        
        tk.Label(self,text="BikeServ",font=("Arial",22,"bold"),bg=BG,fg=TEXT).pack()

        tk.Label(self,text="Management System",font=("Arial",10),
                 bg=BG,fg=MUTED).pack(pady=(0,30))
        
        #___card___
        card=tk.Frame(self,bg=PANEL)
        card.pack(padx=40,fill="x")


        tk.Label(card,text="Sign In",font=("Arial",14,"bold"),
                 bg=PANEL,fg=ACCENT).pack(pady=(20,15))
        
        #Username
        tk.Label(card,text="Username",font=("Arial",11),
                 bg=PANEL,fg=MUTED).pack(anchor="w",padx=20)
        
        self._user_entry=tk.Entry(card,font=("Arial",12),
                                  bg=ENTRY_BG,fg=TEXT,
                                  insertbackground=TEXT,
                                  relief="flat",highlightthickness=1,
                                  highlightbackground=MUTED,
                                  highlightcolor=ACCENT)

        self._user_entry.pack(fill="x",padx=20,pady=(4,12))


        #password
        tk.Label(card,text="Password",font=("Arial",11),
                 bg=PANEL,fg=MUTED).pack(anchor="w",padx=20)
        

        self._pass_entry=tk.Entry(card,font=("Arial",12),
                                  bg=ENTRY_BG,fg=TEXT,
                                  insertbackground=TEXT,
                                  relief="flat",highlightthickness=1,
                                  highlightbackground=MUTED,
                                  highlightcolor=ACCENT,
                                  show="*")
        self._pass_entry.pack(fill="x",padx=20,pady=(4,20))


        #Login Button
        tk.Button(card,text="Login",command=self._login,
                  font=("Arial",12,"bold"),bg=ACCENT,fg="white",
                  activebackground=SUCCESS,activeforeground="white",
                  bd=0,pady=10,cursor="hand2",relief="flat").pack(fill="x",padx=20,pady=(0,20))
        

        # Error Label
        self._error_label=tk.Label(self,text="",
                                   font=("Arial",10),bg=BG,fg=DANGER)
        

        self._error_label.pack(pady=(10,0))

        # Enter key diya login hobe
        self.bind("<Return>",lambda e:self._login())


        # Username field cursor 
        self._user_entry.focus()
    
    def _login(self):
        username=self._user_entry.get().strip()
        password=self._pass_entry.get().strip()


        if not username or not password:
            self._error_label.config(text="⚠ Please Enter Username ও Password")
            return
        
        if username == ADMIN_USERNAME and password==ADMIN_PASSWORD:
            self.destroy()       # Login window off
            self._open_main()    # Main window open
        else:
            self._error_label.config(text="❌ Username Or Password Wrong.")
            self._pass_entry.delete(0,tk.END)
            self._pass_entry.focus()
    
    def _open_main(self):
        from gui import BikeServiceApp
        app=BikeServiceApp()
        app.mainloop()

#___Entry point_
if __name__=="__main__":
    app=LoginApp()
    app.mainloop()

        