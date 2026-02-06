import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from Materials import material_library
from Shapes import *
import numpy as np
from ObjectInFluid import *

class SimulationGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Simulation GUI")
        self.master.geometry("1500x600")

        # Store shape classes
        self.shape_classes = {cls.__name__: cls for cls in Shape.__subclasses__()}

        # Create a frame for controls to keep them compact
        self.controls_frame = tk.Frame(master)
        self.controls_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nw")

        # Object material selection
        self.object_material_label = tk.Label(self.controls_frame, text="Select Object Material:")
        self.object_material_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.object_material_var = tk.StringVar(master)
        self.object_material_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.object_material_var, width=15)
        self.object_material_dropdown['values'] = list(material_library.keys())
        self.object_material_dropdown.grid(row=0, column=1, padx=5, pady=5)
        self.object_material_dropdown.insert(0,'ice')  # Set default selection

        # Fluid material selection
        self.fluid_material_label = tk.Label(self.controls_frame, text="Select Fluid Material:")
        self.fluid_material_label.grid(row=1, column=0, padx=5, pady=5, sticky="w")
        
        self.fluid_material_var = tk.StringVar(master)
        self.fluid_material_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.fluid_material_var, width=15)
        self.fluid_material_dropdown['values'] = list(material_library.keys())
        self.fluid_material_dropdown.grid(row=1, column=1, padx=5, pady=5)
        self.fluid_material_dropdown.insert(0,'water')  # Set default selection

        # Gas material selection
        self.gas_material_label = tk.Label(self.controls_frame, text="Select Gas Material:")
        self.gas_material_label.grid(row=2, column=0, padx=5, pady=5, sticky="w")
        
        self.gas_material_var = tk.StringVar(master)
        self.gas_material_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.gas_material_var, width=15)
        self.gas_material_dropdown['values'] = list(material_library.keys())
        self.gas_material_dropdown.grid(row=2, column=1, padx=5, pady=5)
        self.gas_material_dropdown.insert(0,'air')  # Set default selection

        # Shape selection
        self.shape_label = tk.Label(self.controls_frame, text="Select Shape:")
        self.shape_label.grid(row=3, column=0, padx=5, pady=5, sticky="w")

        self.shape_var = tk.StringVar(master)
        self.shape_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.shape_var, width=15)
        self.shape_dropdown['values'] = list(self.shape_classes.keys())
        self.shape_dropdown.grid(row=3, column=1, padx=5, pady=5)
        self.shape_dropdown.bind("<<ComboboxSelected>>", self.shape_options)

        # Frame for shape-specific inputs
        self.input_frame = tk.Frame(self.controls_frame)
        self.input_frame.grid(row=4, column=0, padx=5, pady=5, sticky="w", columnspan=2)

        # Initial position, velocity, time_length and time_step inputs:
        self.pos_label = tk.Label(self.controls_frame, text="Initial position:")
        self.pos_label.grid(row=5, column=0, padx=5, pady=5, sticky="w")
        self.pos_entry = tk.Entry(self.controls_frame, width=15)
        self.pos_entry.grid(row=5, column=1, padx=5, pady=5)

        self.vel_label = tk.Label(self.controls_frame, text="Initial velocity:")
        self.vel_label.grid(row=6, column=0, padx=5, pady=5, sticky="w")
        self.vel_entry = tk.Entry(self.controls_frame, width=15)
        self.vel_entry.grid(row=6, column=1, padx=5, pady=5)

        self.time_length_label = tk.Label(self.controls_frame, text="Time length:")
        self.time_length_label.grid(row=7, column=0, padx=5, pady=5, sticky="w")
        self.time_length_entry = tk.Entry(self.controls_frame, width=15)
        self.time_length_entry.grid(row=7, column=1, padx=5, pady=5)
        self.time_length_entry.insert(0, "100")  # Default value

        self.time_step_label = tk.Label(self.controls_frame, text="Time step:")
        self.time_step_label.grid(row=8, column=0, padx=5, pady=5, sticky="w")
        self.time_step_entry = tk.Entry(self.controls_frame, width=15)
        self.time_step_entry.grid(row=8, column=1, padx=5, pady=5)
        self.time_step_entry.insert(0, "0.001")  # Default value

        self.start_button = tk.Button(self.controls_frame, text="Start Simulation", command=self.start_simulation)
        self.start_button.grid(row=9, column=0, columnspan=2, pady=10)

        self.show_position_var = tk.BooleanVar(value=True)
        self.show_velocity_var = tk.BooleanVar(value=True)
        self.show_acceleration_var = tk.BooleanVar(value=True)

        self.show_position_checkbox = tk.Checkbutton(self.controls_frame, text="Show Position", variable=self.show_position_var)
        self.show_position_checkbox.grid(row=11, column=0, padx=5, pady=5, sticky="w")
        
        self.show_velocity_checkbox = tk.Checkbutton(self.controls_frame, text="Show Velocity", variable=self.show_velocity_var)
        self.show_velocity_checkbox.grid(row=12, column=0, padx=5, pady=5, sticky="w")

        self.show_acceleration_checkbox = tk.Checkbutton(self.controls_frame, text="Show Acceleration", variable=self.show_acceleration_var)
        self.show_acceleration_checkbox.grid(row=13, column=0, padx=5, pady=5, sticky="w")

        self.show_position_checkbox.config(command=self.update_plot_visibility)
        self.show_velocity_checkbox.config(command=self.update_plot_visibility)
        self.show_acceleration_checkbox.config(command=self.update_plot_visibility) 

        # Canvas for animation
        self.canvas_frame = tk.Frame(master, bd=1, relief=tk.SUNKEN)
        self.canvas_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        # Configure grid weights to make canvas expandable
        master.grid_columnconfigure(1, weight=1)
        master.grid_rowconfigure(0, weight=1)
        
        # Set up the window close handler
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Initialize animation-related attributes
        self.anim = None
        self.fig = None
        self.canvas = None

        # Output 
        self.output_label = tk.Label(self.controls_frame, text="", justify="left", anchor="w")
        self.output_label.grid(row=10, column=0, columnspan=2, sticky="w", pady=(5, 0))

    def on_closing(self):

        # Stop the animation if it exists
        if hasattr(self, 'anim') and self.anim is not None:
            self.anim.event_source.stop()
            self.anim._fig.clf()

        # Close any matplotlib figures
        if hasattr(self, 'fig') and self.fig is not None:
            plt.close(self.fig)
    
        # Destroy the tkinter window
        self.master.destroy()

    def shape_options(self, event=None):
        # Clear previous inputs
        for widget in self.input_frame.winfo_children():
            widget.destroy()

        selected_shape = self.shape_var.get()
        ShapeClass = self.shape_classes.get(selected_shape)

        if not ShapeClass:
            return
        
        parameters = getattr(ShapeClass, 'required_parameters', [])

        self.input_entries = {}
        for i, param in enumerate(parameters):
            label = tk.Label(self.input_frame, text=param.replace("_", " ").title() + ":")
            label.grid(row = i, column=0, padx=5, pady=5, sticky="w")

            entry = tk.Entry(self.input_frame)
            entry.grid(row = i, column=1, padx=5, pady=5)
            self.input_entries[param] = entry

    def start_simulation(self):
        if hasattr(self, 'anim') and self.anim is not None:
            try:
                self.anim.event_source.stop()
            except AttributeError:
                pass
        if self.fig:
            plt.close(self.fig)
            self.fig = None
        
        if hasattr(self, 'canvas') and self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
        # Clear previous canvas
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

        # Get initial position, velocity, time_length and timestep from entries
        try:
            pos0 = -float(self.pos_entry.get())
            vel0 = -float(self.vel_entry.get())
            time_length = float(self.time_length_entry.get())
            time_step = float(self.time_step_entry.get())
        except ValueError:
            messagebox.showerror("Input Error")
            return

        # Get selected materials
        material_object_name = self.object_material_var.get()
        material_fluid_name = self.fluid_material_var.get()
        material_gas_name = self.gas_material_var.get()

        material_object = material_library.get(material_object_name)
        material_fluid = material_library.get(material_fluid_name)
        material_gas = material_library.get(material_gas_name)

        # Get selected shape
        shape_name = self.shape_var.get()
        ShapeClass = self.shape_classes.get(shape_name)

        # Get shape parameters from entries
        shape_kwargs = {}
        for param, entry in self.input_entries.items():
            try:
                shape_kwargs[param] = float(entry.get())
            except ValueError:
                messagebox.showerror("Input Error")
                return

        # Create shape instance
        shape_instance = ShapeClass(**shape_kwargs)

        # Create the object, fluid, and gas types
        object_type = TypeOfObject(material=material_object, shape=shape_instance, temperature_object=0)
        fluid_type = TypeOfFluid(material=material_fluid, temperature_fluid=0)
        gas_type = TypeOfGas(material=material_gas, temperature_gas=0)

        # Create simulation object
        simulation = ObjectInFluid(object_type, fluid_type, gas_type)

        # Run simulation
        N_iterations = int(time_length / time_step)
        h = time_step

        positions, velocities, acc, time_to_equilibrium = simulation.update_verlet(pos0=pos0, vel0=vel0, N_iterations=N_iterations, h=h)
        times = np.linspace(0, N_iterations * h, N_iterations)

        # Start animation
        animator = AnimationBlockInFluid(simulation, positions, velocities, acc, times)
        self.animator = animator
        fig, anim = animator.animate(interval=30, step=100)

        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

        self.fig = fig
        self.anim = anim
        self.canvas = canvas

        self.update_plot_visibility()

        # Output
        result_text = ""
        try:
            equilibrium_pos = -simulation.equilibrium()
            result_text += f"Equilibrium position: {equilibrium_pos:.2f} m\n"
        except ValueError:
            equilibrium_pos = None

        try:
            percentage_volume_influid = 100 * simulation.object.volume_in_fluid(-equilibrium_pos) / simulation.object.volume()
            result_text += f"Percentage of object under {material_fluid_name}: {percentage_volume_influid:.2f} %\n"
        except ValueError:
            percentage_volume_influid = None

        if time_to_equilibrium is not None:
            result_text += f"Time till equilibrium: {time_to_equilibrium:.2f} s\n"

        else:
            result_text += "Time till equilibrium: Not reached\n"


        self.output_label.config(
            text=result_text
        )

    def update_plot_visibility(self):
        if not hasattr(self, 'animator') or self.animator is None:
            return

        # Update the visibility of the position plot
        if not self.show_position_var.get():
            self.animator.animated_pos.set_visible(False)
        else:
            self.animator.animated_pos.set_visible(True)

        # Update the visibility of the velocity plot
        if not self.show_velocity_var.get():
            self.animator.animated_vel.set_visible(False)
        else:
            self.animator.animated_vel.set_visible(True)

        # Update the visibility of the acceleration plot
        if not self.show_acceleration_var.get():
            self.animator.animated_acc.set_visible(False)
        else:
            self.animator.animated_acc.set_visible(True)

        # Force a redraw of the canvas to reflect visibility changes
        if hasattr(self, 'canvas') and self.canvas is not None:
            self.canvas.draw_idle()




if __name__ == "__main__":
    root = tk.Tk()
    gui = SimulationGUI(root)
    root.mainloop()

# Include colour specific to the materials in the plot
# Include temperature dependent melting
# Include in gui a way to insert data to the material library
# Fix the cylinder figure to be a rectangle and not a square