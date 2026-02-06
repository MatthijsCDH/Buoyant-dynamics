import math
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

class Shape:
    def volume(self):
        raise NotImplementedError
    def volume_in_fluid(self,position):
        raise NotImplementedError
    def surface_area_above(self):
        raise NotImplementedError
    def surface_area_below(self):
        raise NotImplementedError
    def height(self):
        raise NotImplementedError
    def drag_coefficient(self):
        raise NotImplementedError
    def plot_shape(self, position, ax, color='gray'):
        raise NotImplementedError

    

class Cube(Shape):
    required_parameters = ['side_length']
    def __init__(self, side_length):
        self.side_length = side_length

    def volume(self):
        return self.side_length**3
    
    def volume_in_fluid(self,position):
        if -self.side_length + position > 0:
            return self.volume()
        elif position < 0:
            return 0
        else:
            return position*self.side_length**2
        
    def surface_area_above(self,  position=None):
        return self.side_length**2
    
    def surface_area_below(self, position=None):
        return self.surface_area_above()
    
    def height(self):
        return self.side_length
    
    def drag_coefficient(self):
        return 1.05
    
    def plot_shape(self, position, ax):
        Square = Rectangle(
            (-self.side_length / 2, -position - self.side_length/ 2),
            self.side_length, self.side_length,
            linewidth=2, edgecolor='turquoise', facecolor='turquoise'
        )
        ax.add_patch(Square)
        return Square
    
class Cylinder(Shape):
    required_parameters = ['side_length', 'radius']
    def __init__(self, side_length, radius):
        self.side_length = side_length
        self.radius = radius

    def volume(self):
        return math.pi * self.radius**2 * self.side_length
    
    def volume_in_fluid(self,position):
        if position - self.side_length > 0:
            return self.volume()
        elif position < 0:
            return 0
        else:
            return position*math.pi*self.radius**2

    def surface_area_above(self, position=None):
        return math.pi * self.radius**2
    
    def surface_area_below(self, position=None):
        return self.surface_area_above()
    
    def height(self):
        return self.side_length
    
    def drag_coefficient(self):
        return 1.15
    
    def plot_shape(self, ax, position):
        Cylindershape = Rectangle(
            (-self.radius, -position - self.side_length / 2),
            2 * self.radius, self.side_length,
            linewidth=2, edgecolor='turquoise', facecolor='turquoise'
        )
        ax.add_patch(Cylindershape)
        return Cylindershape

class Sphere(Shape):
    required_parameters = ['radius']
    def __init__(self, radius):
        self.radius = radius

    def volume(self):
        return (4/3) * math.pi * self.radius**3
    
    def volume_in_fluid(self,position):
        if position - 2*self.radius > 0:
            return self.volume()
        elif position < 0:
            return 0
        else:
            return math.pi*(self.radius*position**2-position**3/3)

    def surface_area_above(self, position=None):
        return 2 * math.pi * self.radius**2
    
    def surface_area_below(self, position=None):
        return 2 * math.pi * self.radius**2
    
    def height(self):
        return 2 * self.radius
    
    def drag_coefficient(self):
        return 0.47

    def plot_shape(self, ax, position):
        circle = plt.Circle((0, -position), self.radius, linewidth=2, edgecolor='turquoise', facecolor='turquoise')
        ax.add_patch(circle)
        return circle

__all__ = ['Shape','Cube', 'Cylinder', 'Sphere']