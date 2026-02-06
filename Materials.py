class Material:
    def __init__(self, name, density, colour, melting_point=None, thermal_conductivity=None, specific_heat=None):
        self.name = name
        self.density = density
        self.melting_point = melting_point
        self.thermal_conductivity = thermal_conductivity
        self.specific_heat = specific_heat
        self.colour = colour

    def __repr__(self):
        return f"{self.name} (ρ={self.density} kg/m³)"

# Predefined materials
material_library = {
    "ice": Material("Ice", density=0.9167, melting_point=0, colour="white"),
    "water": Material("Water", density=0.9998, colour="transparent"),
    "wood": Material("Wood", density=0.600, colour="brown"),
    "aluminum": Material("Aluminum", density=2.700, melting_point=660, colour="silver"),
    "steel": Material("Steel", density=7.850, melting_point=1370, colour="gray"),
    "copper": Material("Copper", density=8.960, melting_point=1085, colour="reddish-brown"),
    "gold": Material("Gold", density=19.300, melting_point=1064, colour="golden"),
    "silver": Material("Silver", density=10.490, melting_point=961.8, colour="silver"),
    "air": Material("Air", density=1.225, melting_point=None, colour="transparent"),
}