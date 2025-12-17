import customtkinter as ctk
import random
from tkinter import colorchooser, filedialog
from PIL import ImageGrab, Image, ImageTk

app = ctk.CTk()
app.attributes("-fullscreen", True)
app.title("Malování v2")

#region Maty
# Maty logika a něco mýho k tomu

def get_color(cnvs, event):
    x, y = cnvs.winfo_rootx()+event.x, cnvs.winfo_rooty()+event.y
    # x, y = cnvs.winfo_pointerx(), cnvs.winfo_pointery()
    image = ImageGrab.grab((x, y, x+1, y+1)) # 1 pixel image
    return image.getpixel((0, 0))

class Velikost(ctk.CTkEntry):
    def __init__(self, master: any):
        self.str_value = ctk.StringVar(master, 4)
        super().__init__(master, textvariable=self.str_value, height=50, width=150, font=("Helvetica", 18, "bold"))
        self.grid(row=0,column=1)
    def value(self):
        return int(self.str_value.get())

class ColorPick(ctk.CTkButton):
    def __init__(self, master: any, text: str = "Vyber barvu", column: int = 0, row: int = 0, **kwargs):
        super().__init__(master, text=text, font=("Helvetica", 18, "bold"), command=self.choose_color, fg_color="#000000", **kwargs, width=150, height=50)
        self.color = (None, "black")
        self.grid(row=row,column=column)
    def choose_color(self):
        last_color = self.color
        self.color = colorchooser.askcolor(title="Select a Color")
        if self.color == (None, None):
            self.color = last_color
            return
        self.change_bg(self.color[1])
        # print(self.color)
    def change_bg(self, color):
        self.configure(fg_color=color)
    def get_hex(self):
        # the_hex = "#" + self.color.split("#")[1]
        return self.color[1]#the_hex
    
class ToolPick(ctk.CTkOptionMenu):
    def __init__(self, master: any, **kwargs):
        self.values = ["brush", "rectangle", "oval", "circle", "line", "text", "get color", "eraser", "spray", "bucket"]
        self.tool = ctk.Variable(master, "brush")
        super().__init__(master, values=self.values, variable=self.tool, **kwargs)

class DrawSpace(ctk.CTkCanvas):
    def __init__(self, master: any, size: Velikost, color_pick: ColorPick, tool_pick: ToolPick, fill_pick: ColorPick, *args, **kwargs):
        self.bg_color = "white"
        super().__init__(master, bg=self.bg_color, cursor="circle", *args, **kwargs)
        self.size = size
        self.last_x = None
        self.last_y = None
        self.temporary_rect = None
        self.temporary_oval = None
        self.temporary_line = None
        self.cursor = None
        # self.tool = "brush" # brush, rectangle

        def optimize(e):
            x = master.winfo_rootx() + self.winfo_x()
            y = master.winfo_rooty() + self.winfo_y()
            w = x + self.winfo_width()
            h = y + self.winfo_height()

            img = ImageGrab.grab((x, y, w, h))

            self.tk_img = ImageTk.PhotoImage(img)

            self.delete("all")

            cx = self.winfo_width() // 2
            cy = self.winfo_height() // 2
            self.create_image(cx, cy, image=self.tk_img, anchor="center")


        def spray(event,density = 20): # chatgpt
            x, y = event.x, event.y
            r = size.value()          # radius spreje

            for _ in range(density):
                # náhodný bod v okruhu r
                dx = random.randint(-r, r)
                dy = random.randint(-r, r)

                # zajistí, že bod je uvnitř kruhu, ne čtverce
                if dx**2 + dy**2 <= r**2:
                    self.create_oval(
                        x + dx, y + dy, x + dx + 1, y + dy + 1,
                        fill=color_pick.get_hex(), outline=""
                    )

        def draw_motion(e):
            xy = (e.x, e.y)
            if tool_pick.tool.get() == "brush" or tool_pick.tool.get() == "eraser":
                eraser_fill = self.bg_color if tool_pick.tool.get() == "eraser" else color_pick.get_hex()
                new_x = e.x#-2
                new_y = e.y#-2
                if (self.last_x,self.last_y) != (None,None):
                    self.create_line(self.last_x,self.last_y,new_x,new_y,width=size.value(), capstyle="round", smooth=True, fill=eraser_fill)
                else:
                    self.create_line(new_x,new_y,new_x,new_y,width=size.value(), capstyle="round", smooth=True, fill=eraser_fill)
                self.last_x = new_x
                self.last_y = new_y
            elif tool_pick.tool.get() in ("rectangle", "oval", "circle", "line"):
                if tool_pick.tool.get() in ("rectangle",):
                # self.create_rectangle(self.last_x, self.last_y, e.x, e.y, width=self.size.value(), outline=color_pick.get_hex(), fill=filling)
                    if self.temporary_rect:
                        self.coords(self.temporary_rect,self.last_x, self.last_y, e.x, e.y)
                elif tool_pick.tool.get() in ("oval", "circle"):
                    if tool_pick.tool.get() == "circle":
                        diameter = min(abs(e.x - self.last_x), abs(e.y - self.last_y))
                        xy = (self.last_x + diameter*(-1 if e.x-self.last_x<0 else 1),self.last_y + diameter*(-1 if e.y-self.last_y<0 else 1))
                    # self.create_oval((self.last_x, self.last_y), xy, width=self.size.value(), outline=color_pick.get_hex(), fill=filling)
                    if self.temporary_oval:
                        self.coords(self.temporary_oval,*(self.last_x, self.last_y), *xy)
                elif tool_pick.tool.get() == "line":
                    if self.temporary_line:
                        self.coords(self.temporary_line,*(self.last_x, self.last_y), *xy)
            # elif tool_pick.tool.get() == "eraser":
            #     to_erase = self.find_overlapping(e.x,e.y,e.x,e.y)
            #     self.delete(*to_erase)
            elif tool_pick.tool.get() == "spray": spray(e, 5*size.value())
        def draw_pressed(e):
            filling = fill_pick.get_hex()
            if tool_pick.tool.get() == "brush" or tool_pick.tool.get() == "eraser":
                eraser_fill = self.bg_color if tool_pick.tool.get() == "eraser" else color_pick.get_hex()
                self.create_aa_circle(e.x,e.y,int(size.value()/2),fill=eraser_fill)
                rad = int(size.value()/2)
            elif tool_pick.tool.get() in ("rectangle", "oval", "circle", "line"):
                self.last_x = e.x
                self.last_y = e.y
                xy = (e.x,e.y)
                if tool_pick.tool.get() == "rectangle":
                    self.temporary_rect = self.create_rectangle(self.last_x, self.last_y, e.x, e.y, width=self.size.value(), outline=color_pick.get_hex(), fill=fill_pick.get_hex())
                elif tool_pick.tool.get() in ("oval", "circle"):
                    if tool_pick.tool.get() == "circle":
                        diameter = min(abs(e.x - self.last_x), abs(e.y - self.last_y))
                        xy = (self.last_x + diameter*(-1 if e.x-self.last_x<0 else 1),self.last_y + diameter*(-1 if e.y-self.last_y<0 else 1))
                    self.temporary_oval = self.create_oval((self.last_x, self.last_y), xy, width=self.size.value(), outline=color_pick.get_hex(), fill=filling)
                elif tool_pick.tool.get() == "line":
                    self.temporary_line = self.create_line((self.last_x, self.last_y), xy, width=self.size.value(), fill=color_pick.get_hex(), smooth=True, capstyle="round")
            elif tool_pick.tool.get() == "text":
                dialog_text = ctk.CTkInputDialog(title="Text", text="Napiš text:")
                self.create_text(e.x,e.y, fill=color_pick.get_hex(), text=dialog_text.get_input(), font=("Arial", self.size.value()+7))
            elif tool_pick.tool.get() == "get color":
                colour = get_color(self, e)
                color_pick.color = (None, f"#{hex(colour[0])[2:].zfill(2)}{hex(colour[1])[2:].zfill(2)}{hex(colour[2])[2:].zfill(2)}")
                color_pick.change_bg(color_pick.color[1])
            # elif tool_pick.tool.get() == "eraser":
            #     to_erase = self.find_overlapping(e.x,e.y,e.x,e.y)
            #     self.delete(*to_erase)
            elif tool_pick.tool.get() == "spray": spray(e)
            elif tool_pick.tool.get() == "bucket":
                self.bg_color = color_pick.get_hex()
                self.configure(bg=self.bg_color)
        self.bind("<B1-Motion>",draw_motion)
        self.bind("<Button-1>",draw_pressed) #self.create_rectangle(e.x-2,e.y-2,e.x+2,e.y+2, fill="black")
        def draw_released(e):
            # if fill_pick.get_hex() == "transparent":
            #     filling = None
            # else:
            filling = fill_pick.get_hex()
            if tool_pick.tool.get() == "brush":
                self.last_x = None
                self.last_y = None
            else:
                self.last_x = None
                self.last_y = None
            optimize(e)
        self.bind("<ButtonRelease-1>", draw_released)

        def show_cursor(e):
            # self.cursor = e.widget.create_aa_circle(e.x,e.y,int(self.size.value()/2), fill = color_pick.get_hex())
            rad = int(self.size.value()/2)
            self.cursor = self.create_oval(e.x-rad,e.y-rad,e.x+rad,e.y+rad, fill="white", outline="black")
            self.tag_raise(self.cursor)
            self.configure(cursor="none")
        def move_cursor(e):
            rad = int(self.size.value()/2)
            self.coords(self.cursor, e.x-rad,e.y-rad,e.x+rad,e.y+rad)
            self.tag_raise(self.cursor)
        def hide_cursor(e):
            self.delete(self.cursor)
            self.cursor = None
            self.configure(cursor="circle")
        # ukázka curzoru
        self.bind("<Button-3>", show_cursor)
        self.bind("<B3-Motion>",move_cursor)
        self.bind("<ButtonRelease-3>", hide_cursor)
        # self.create_aa_circle()
        # self.delete()
        self.place(x=75, y=100, relwidth=1, width=-100, relheight=1, height=-125)

toolbarCon = ctk.CTkFrame(app, height=100, fg_color="transparent")
toolbarCon.place(x=25, y=0, relwidth=1)

toolbar = ctk.CTkFrame(toolbarCon, height=90)
toolbar.pack(fill="both", expand=True, padx=(0, 50), pady=5)
toolbar.columnconfigure((0,1,2,3,4), weight=1)
toolbar.rowconfigure((0), weight=1)
toolbar.grid_propagate(False)

velikost = Velikost(toolbar)
color_pick = ColorPick(toolbar, column=2, text="Vyber primární barvu")
fill_pick = ColorPick(toolbar, column=3, text="Vyber barvu výplně")
tool_pick = ToolPick(toolbar)
draw_space = DrawSpace(app, velikost, color_pick, tool_pick, fill_pick)

#endregion

class NotImplementedDialog(ctk.CTkToplevel):
    def __init__(self, parent, title="Smůla", message="Tato funkce není implementována."):
        super().__init__(parent)

        self.title(title)
        self.geometry("300x150")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()  # modal dialog

        label = ctk.CTkLabel(self, text=message, wraplength=260)
        label.pack(pady=30, padx=20)

        ok_button = ctk.CTkButton(self, text="OK", command=self.destroy)
        ok_button.pack(pady=10)

def testing():
    NotImplementedDialog(app)
    buttons["Pencil"].clicked()

# Sidebar
sidebarCon = ctk.CTkFrame(app, width=75, fg_color="transparent")
sidebarCon.place(x=0, y=0, relheight=1)
sidebarCon.pack_propagate(False)

sidebar = ctk.CTkFrame(sidebarCon)
sidebar.pack(fill="both", expand=True, padx=5, pady=(5, 25))
sidebar.pack_propagate(False)
sidebar.rowconfigure((0,1,2,3), weight=1)
sidebar.columnconfigure((0), weight=1)
sidebar.grid_propagate(False)

class ToolbarContainer(ctk.CTkFrame):
    def __init__(self, master, position, rows):
        super().__init__(master, fg_color="transparent")
        self.grid(row=position, column=0)
        columnsTuple = tuple(range(rows))
        self.columnconfigure(columnsTuple, weight=1)

class ModeButton(ctk.CTkButton):
    def __init__(self, master, image, command, active, position):
        self.active = active
        self.command = command
        super().__init__(master,text="",image=image,command=self.clicked,hover=False,width=48,height=48,fg_color="transparent")
        if self.active: self.configure(fg_color="#F28C28")
        self.grid(row=position,column=0, pady=15)
    
    def clicked(self):
        if self.active: return
        else:
            self.command()
            fireEvent(eventListeners)
            self.configure(fg_color="#F28C28")
            self.active = True

    def turnOff(self):
        if not self.active: return
        self.active = False
        self.configure(fg_color="transparent")

# Dictionaries
images = {
    # Basic Tools
    "Pencil": ctk.CTkImage(light_image=Image.open("images/Pencil.png"), size=(48,48)),
    "Rubber": ctk.CTkImage(light_image=Image.open("images/Rubber.png"), size=(48,48)),

    # Shape Tools
    "Line": ctk.CTkImage(light_image=Image.open("images/Line.png"), size=(48,48)),
    "Rectangle": ctk.CTkImage(light_image=Image.open("images/Rectangle.png"), size=(48,48)),
    "Circle": ctk.CTkImage(light_image=Image.open("images/Circle.png"), size=(48,48)),
    "Elipse": ctk.CTkImage(light_image=Image.open("images/Elipse.png"), size=(48,48)),

    # Advanced Tools
    "ColorPicker": ctk.CTkImage(light_image=Image.open("images/ColorPicker.png"), size=(48,48)),
    "Bucket": ctk.CTkImage(light_image=Image.open("images/Bucket.png"), size=(48,48)),
    "Spray": ctk.CTkImage(light_image=Image.open("images/Spray.png"), size=(48,48)),

    # Miscellaneous Tools
    "AreaChoose": ctk.CTkImage(light_image=Image.open("images/AreaChoose.png"), size=(48,48)),
    "Words": ctk.CTkImage(light_image=Image.open("images/Words.png"), size=(48,48)),
}

toolbars = {
    "basicTools": ToolbarContainer(
        master=sidebar,
        position=0,
        rows=2,
    ),
    "shapeTools": ToolbarContainer(
        master=sidebar,
        position=1,
        rows=4,
    ),
    "advancedTools": ToolbarContainer(
        master=sidebar,
        position=2,
        rows=3,
    ),
    "miscellaneousTools": ToolbarContainer(
        master=sidebar,
        position=3,
        rows=2,
    ),
}



buttons = {
    # Basic Tools
    "Pencil": ModeButton(
        master=toolbars["basicTools"],
        image=images["Pencil"],
        command=lambda: tool_pick.tool.set("brush"),
        active=True,
        position=0,
    ),
    "Rubber": ModeButton(
        master=toolbars["basicTools"],
        image=images["Rubber"],
        command=lambda: tool_pick.tool.set("eraser"),
        active=False,
        position=1,
    ),

    # Shape Tools
    "Line": ModeButton(
        master=toolbars["shapeTools"],
        image=images["Line"],
        command=lambda: tool_pick.tool.set("line"),
        active=False,
        position=0,
    ),
    "Rectangle": ModeButton(
        master=toolbars["shapeTools"],
        image=images["Rectangle"],
        command=lambda: tool_pick.tool.set("rectangle"),
        active=False,
        position=1,
    ),
    "Circle": ModeButton(
        master=toolbars["shapeTools"],
        image=images["Circle"],
        command=lambda: tool_pick.tool.set("circle"),
        active=False,
        position=2,
    ),
    "Elipse": ModeButton(
        master=toolbars["shapeTools"],
        image=images["Elipse"],
        command=lambda: tool_pick.tool.set("oval"),
        active=False,
        position=3,
    ),

    # Advanced Tools
    "ColorPicker": ModeButton(
        master=toolbars["advancedTools"],
        image=images["ColorPicker"],
        command=lambda: tool_pick.tool.set("get color"),
        active=False,
        position=0,
    ),
    "Bucket": ModeButton(
        master=toolbars["advancedTools"],
        image=images["Bucket"],
        command=testing,#lambda: tool_pick.tool.set("bucket")
        active=False,
        position=1,
    ),
    "Spray": ModeButton(
        master=toolbars["advancedTools"],
        image=images["Spray"],
        command=lambda: tool_pick.tool.set("spray"),
        active=False,
        position=2,
    ),

    # Miscellaneous Tools
    "AreaChoose": ModeButton(
        master=toolbars["miscellaneousTools"],
        image=images["AreaChoose"],
        command=testing,
        active=False,
        position=0,
    ),
    "Words": ModeButton(
        master=toolbars["miscellaneousTools"],
        image=images["Words"],
        command=lambda: tool_pick.tool.set("text"),
        active=False,
        position=1,
    ),
}

# Event Listeners
eventListeners = []

def fireEvent(listeners):
    for listener in listeners:
        listener()

for name, button in buttons.items():
    def make_listener(b):
        return lambda: b.turnOff()

    listener = make_listener(button)
    eventListeners.append(listener)

def resize_buttons(new_size):
    for btn in buttons.values():
        btn.configure(width=new_size+16, height=new_size)
        img = btn.cget("image")
        img.configure(size=(new_size, new_size))


def on_resize(event):
    size = max(36, event.height // 30)
    resize_buttons(size)

app.bind("<Configure>", on_resize)

# Delete Btn
def clearCanva():
    draw_space.delete("all")
delBtn = ctk.CTkButton(toolbar, text="Vymazat", command=clearCanva, font=("Helvetica", 18, "bold"), height=50, width=150)
delBtn.grid(row=0, column=4)

# Save Btn
def saveCanva():
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG image", "*.png"), ("JPEG image", "*.jpg")]
    )

    if not file_path:
        return

    app.update()

    x = draw_space.winfo_rootx()
    y = draw_space.winfo_rooty()
    x1 = x + draw_space.winfo_width()
    y1 = y + draw_space.winfo_height()


    ImageGrab.grab().crop((x, y, x1, y1)).save(file_path)

saveBtn = ctk.CTkButton(toolbar, text="Uložit", command=saveCanva, font=("Helvetica", 18, "bold"), height=50, width=150)
saveBtn.grid(row=0, column=0)

# Main Loop
app.mainloop()