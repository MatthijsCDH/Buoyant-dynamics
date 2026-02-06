import numpy as np
import math
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('TkAgg')  
import matplotlib.animation as animation
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle
from Materials import material_library
from scipy.optimize import root_scalar
from Shapes import *


class TypeOfObject:
    def __init__(self, material, temperature_object, shape: Shape):
        if not isinstance(shape, Shape):
             raise TypeError("shape must be an instance of Shape")
        self.material = material
        self.shape = shape
        self.temperature_object = temperature_object

    def volume(self):
        return self.shape.volume()

    def volume_in_fluid(self, position):
        return self.shape.volume_in_fluid(position)

    def surface_area_above(self,position = None):
        return self.shape.surface_area_above(position)

    def surface_area_below(self, position = None):
        return self.shape.surface_area_below(position)

    def density(self):
        return self.material.density
    
    def height(self):
        return self.shape.height()
    
    def drag_coefficient(self):
        return self.shape.drag_coefficient()
    
    def __repr__(self):
        return f"{self.material.name} {self.shape.__class__.__name__}"
    
class TypeOfFluid:
    def __init__(self, material, temperature_fluid):
        self.material = material
        self.temperature_fluid = temperature_fluid
    def density(self):
        return self.material.density
    def __repr__(self):
        return f"{self.material.name} {self.__class__.__name__}"
    
class TypeOfGas:
    def __init__(self, material, temperature_gas):
        self.material = material
        self.temperature_gas = temperature_gas
    def density(self):
        return self.material.density
    def __repr__(self):
        return f"{self.material.name} {self.__class__.__name__}"


class ObjectInFluid:
    def __init__(self, object: TypeOfObject, fluid: TypeOfFluid ,gas: TypeOfGas):
        self.object = object
        self.fluid = fluid
        self.gas = gas
        self.drag_coefficient = object.drag_coefficient()

        self.rho_fluid = fluid.density()
        self.rho_object = object.density()
        self.rho_gas = gas.density()

        self.mass = object.density() * object.volume()
        self.g = 9.81
        self.size = object.height()

        self.temperature_object = object.temperature_object
        self.temperature_fluid = fluid.temperature_fluid
        self.temperature_gas = gas.temperature_gas

    def equilibrium(self):
        V_total = self.object.volume()
        rho_ratio = self.rho_object / self.rho_fluid

        def f(x):
            return self.object.volume_in_fluid(x) - V_total * rho_ratio
        
        # Find bracket dynamically
        a = -2 * self.size
        b = 2 * self.size
        x_vals = np.linspace(a, b, 500)
        f_vals = [f(x) for x in x_vals]

        # Search where function changes sign
        for i in range(len(f_vals) - 1):
            if f_vals[i] * f_vals[i + 1] < 0:
                bracket = (x_vals[i], x_vals[i + 1])
                result = root_scalar(f, bracket=bracket, method='bisect')
                if result.converged:
                    return result.root

        raise ValueError("No equilibrium position found")


    def acceleration(self, position, velocity):
        # This is only true for flat surfaces that encounter the fluid. If an object has a more complex surface, it may be that part of the object is in the fluid and part is still in the gas.
        # However, for simplicity, we assumme that for complex surfaces, the sum of the drag forces is close enough to the drag force of one with a flat surface.
        if position < 0:
            rho_drag = self.rho_gas
        elif position - self.size > 0:
            rho_drag = self.rho_fluid
        elif velocity > 0:
            rho_drag = self.rho_fluid
        else:   
            rho_drag = self.rho_gas

        if velocity > 0:
            surface_area = self.object.surface_area_below(position)
        else:
            surface_area = self.object.surface_area_above(position)

        volume_in_fluid = self.object.volume_in_fluid(position)

        buoyant_force = self.rho_fluid * self.g * volume_in_fluid/self.mass
        gravity_force = self.g
        drag_force = 0.5 * self.drag_coefficient * rho_drag * surface_area * velocity * abs(velocity)/self.mass
        if np.isnan(drag_force) or np.isinf(drag_force):
            drag_force = 0
        elif abs(drag_force) > 1e10:
            drag_force = np.sign(drag_force) * 1e10

        net_force = - buoyant_force + gravity_force - drag_force
        acceleration = net_force

        return acceleration

    
    def update_verlet(self, pos0, vel0, N_iterations, h):
        positions = np.zeros(N_iterations)
        velocities = np.zeros(N_iterations)
        acc = np.zeros(N_iterations)
        time_to_equlibrium = None
    
        positions[0] = pos0
        velocities[0] = vel0
        acc[0] = self.acceleration(pos0, vel0)

        equilibrium_pos = self.equilibrium()
        equilibrium_threshold = 0.01 * self.size
        equilibrium_velocity_threshold = 0.01 

        for t in range(N_iterations-1):
            positions[t+1] = positions[t] + velocities[t]*h + 1/2*acc[t]*h**2
            velocities_half = velocities[t]+1/2*acc[t]*h
            acc[t+1] = self.acceleration(positions[t+1],velocities_half)
            velocities[t+1] = velocities_half + 1/2*acc[t+1]*h
            if np.isnan(velocities[t+1]) or np.isinf(velocities[t+1]):
                velocities[t+1] = 0
            elif abs(velocities[t+1]) > 1e10:
                velocities[t+1] = np.sign(velocities[t+1]) * 1e6

            if time_to_equlibrium is None:
                if abs(positions[t+1] - equilibrium_pos) < equilibrium_threshold and abs(velocities[t+1]) < equilibrium_velocity_threshold:
                    time_to_equlibrium = (t+1)*h
            
    
        return positions, velocities, acc, time_to_equlibrium
    
class AnimationBlockInFluid:
    def __init__(self, simulation: ObjectInFluid, positions, velocities, acc, t):
        self.simulation = simulation
        self.object = simulation.object  # This is the TypeOfObject instance
        self.positions = positions
        self.velocities = velocities
        self.t = t
        self.acc = acc
        self.height = self.object.height()  # Accessing shape-related methods of the object
        self.equilibrium = self.simulation.equilibrium()

    def animate(self, interval=30, step=100, canvas_frame=None):
        fig, axis = plt.subplots(1, 2, figsize=(10, 5))

        self.animated_plot, = axis[0].plot([], [], 'o', markersize=1, color='blue')
        self.animated_pos, = axis[1].plot([], [], '-', linewidth=2, color='red', label='position')
        self.animated_vel, = axis[1].plot([], [], '-', linewidth=1, color='green', label='velocity')
        self.animated_acc, = axis[1].plot([], [], '-', linewidth=1, color='orange', label='acceleration')

        axis[0].set_xlim(-self.height*2.1, self.height*2.1)
        axis[0].set_ylim(-np.max(self.positions)*1.1, -np.min(self.positions)*1.1+self.height)
        axis[0].axhline(y=0, linewidth=2, color='darkblue')

        axis[1].grid(True)
        axis[1].legend()
        axis[1].set_xlim(-2, self.t[-1])
        combined = np.concatenate((self.positions, self.velocities, self.acc))
        axis[1].set_ylim(-np.max(combined)-0.01, -np.min(combined)+0.01)
        axis[1].axhline(y=-self.equilibrium, linewidth=2, color='darkblue', label="equilibrium position")

        self.shape_patch = None
        self.init_shape(axis)
        axis[0].set_aspect('equal')
        anim = FuncAnimation(fig, self.update, frames=range(0, len(self.positions), step), interval=interval, blit=True)

        return fig, anim

    def init_shape(self, axis):
        if isinstance(self.object.shape, Shape):
            self.shape_patch = self.object.shape.plot_shape(position=self.positions[0], ax=axis[0])
        else:
            raise NotImplementedError("Unknown shape for animation.")

    def update(self, frame):
        y = -self.positions[frame]
        if isinstance(self.shape_patch, Rectangle):
            side_length = self.height
            self.shape_patch.set_xy((-side_length / 2, y))
            self.shape_patch.set_width(side_length)
            self.shape_patch.set_height(side_length)
        elif isinstance(self.shape_patch, plt.Circle):
            self.shape_patch.center = (0, y+self.object.shape.radius)
    
        self.animated_plot.set_data([0], [y])
        self.animated_pos.set_data(self.t[:frame], -self.positions[:frame])
        self.animated_vel.set_data(self.t[:frame], -self.velocities[:frame])
        self.animated_acc.set_data(self.t[:frame], self.acc[:frame])
        
        return self.animated_plot, self.shape_patch, self.animated_pos, self.animated_vel, self.animated_acc

__all__ = ["TypeOfObject", "TypeOfFluid", "TypeOfGas", "ObjectInFluid", "AnimationBlockInFluid"]
