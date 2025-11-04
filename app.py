import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
import math
import random
from PIL import Image, ImageDraw, ImageTk
import io

class KolamGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Kolam Pattern Generator")
        self.root.geometry("1200x800")
        
        # Initialize variables
        self.canvas_size = 600
        self.center_x = self.canvas_size // 2
        self.center_y = self.canvas_size // 2
        self.show_construction = tk.BooleanVar()
        self.step_by_step = tk.BooleanVar()
        self.randomized_mode = tk.BooleanVar()
        
        # Style variables
        self.line_thickness = tk.IntVar(value=2)
        self.curve_smoothness = tk.DoubleVar(value=0.5)
        self.dot_size = tk.IntVar(value=6)
        self.dot_color = "#FF0000"
        self.line_color = "#000000"
        
        # Pattern data
        self.layers = []
        self.current_step = 0
        self.total_steps = 0
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Left panel for controls
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        # Input section
        input_frame = ttk.LabelFrame(control_frame, text="Pattern Input", padding="10")
        input_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(input_frame, text="Matrix Pattern:").pack(anchor="w")
        self.pattern_entry = ttk.Entry(input_frame, width=20, font=("Arial", 12))
        self.pattern_entry.pack(fill="x", pady=5)
        self.pattern_entry.insert(0, "7*1")

# Fixed here: use tk.Label instead of ttk.Label for font customization
        tk.Label(input_frame, text="Examples: 7*1, 5*2, 4*3, 6*2*1", font=("Arial", 8)).pack(anchor="w")
        
        # Curve type selection
        curve_frame = ttk.LabelFrame(control_frame, text="Curve Type", padding="10")
        curve_frame.pack(fill="x", pady=(0, 10))
        
        self.curve_type = tk.StringVar(value="arc")
        ttk.Radiobutton(curve_frame, text="Straight Lines", variable=self.curve_type, 
                       value="straight").pack(anchor="w")
        ttk.Radiobutton(curve_frame, text="Arc Curves", variable=self.curve_type, 
                       value="arc").pack(anchor="w")
        ttk.Radiobutton(curve_frame, text="Bezier Curves", variable=self.curve_type, 
                       value="bezier").pack(anchor="w")
        
        # Options
        options_frame = ttk.LabelFrame(control_frame, text="Options", padding="10")
        options_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Checkbutton(options_frame, text="Show Construction Lines", 
                       variable=self.show_construction).pack(anchor="w")
        ttk.Checkbutton(options_frame, text="Randomized Mode", 
                       variable=self.randomized_mode).pack(anchor="w")
        ttk.Checkbutton(options_frame, text="Step-by-Step Mode", 
                       variable=self.step_by_step).pack(anchor="w")
        
        # Style customization
        style_frame = ttk.LabelFrame(control_frame, text="Style", padding="10")
        style_frame.pack(fill="x", pady=(0, 10))
        
        # Line thickness
        ttk.Label(style_frame, text="Line Thickness:").pack(anchor="w")
        thickness_scale = ttk.Scale(style_frame, from_=1, to=10, variable=self.line_thickness, 
                                   orient="horizontal")
        thickness_scale.pack(fill="x")
        
        # Curve smoothness
        ttk.Label(style_frame, text="Curve Smoothness:").pack(anchor="w")
        smoothness_scale = ttk.Scale(style_frame, from_=0.1, to=1.0, variable=self.curve_smoothness, 
                                    orient="horizontal")
        smoothness_scale.pack(fill="x")
        
        # Dot size
        ttk.Label(style_frame, text="Dot Size:").pack(anchor="w")
        dot_scale = ttk.Scale(style_frame, from_=2, to=20, variable=self.dot_size, 
                             orient="horizontal")
        dot_scale.pack(fill="x")
        
        # Color buttons
        color_frame = ttk.Frame(style_frame)
        color_frame.pack(fill="x", pady=5)
        
        ttk.Button(color_frame, text="Dot Color", 
                  command=self.choose_dot_color).pack(side="left", padx=(0, 5))
        ttk.Button(color_frame, text="Line Color", 
                  command=self.choose_line_color).pack(side="left")
        
        # Action buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(button_frame, text="Generate Pattern", 
                  command=self.generate_pattern).pack(fill="x", pady=(0, 5))
        ttk.Button(button_frame, text="Clear Canvas", 
                  command=self.clear_canvas).pack(fill="x", pady=(0, 5))
        ttk.Button(button_frame, text="Save Image", 
                  command=self.save_image).pack(fill="x", pady=(0, 5))
        
        # Step controls (initially hidden)
        self.step_frame = ttk.LabelFrame(control_frame, text="Step Controls", padding="10")
        
        step_button_frame = ttk.Frame(self.step_frame)
        step_button_frame.pack(fill="x")
        
        ttk.Button(step_button_frame, text="Previous", 
                  command=self.prev_step).pack(side="left", padx=(0, 5))
        ttk.Button(step_button_frame, text="Next", 
                  command=self.next_step).pack(side="left")
        
        self.step_label = ttk.Label(self.step_frame, text="Step: 0/0")
        self.step_label.pack(pady=5)
        
        # Canvas frame
        canvas_frame = ttk.LabelFrame(main_frame, text="Kolam Pattern", padding="10")
        canvas_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Create canvas
        self.canvas = tk.Canvas(canvas_frame, width=self.canvas_size, height=self.canvas_size, 
                               bg="white", relief="sunken", borderwidth=2)
        self.canvas.pack(expand=True, fill="both")
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready to generate Kolam patterns")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief="sunken")
        status_bar.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
    def choose_dot_color(self):
        """Open color chooser for dot color"""
        color = colorchooser.askcolor(title="Choose Dot Color")
        if color[1]:
            self.dot_color = color[1]
            
    def choose_line_color(self):
        """Open color chooser for line color"""
        color = colorchooser.askcolor(title="Choose Line Color")
        if color[1]:
            self.line_color = color[1]
    
    def parse_pattern_input(self, pattern_str):
        """
        Parse pattern input string to extract layer configuration
        Examples: '7*1' -> [7], '5*2' -> [5, 10], '4*3*2' -> [4, 12, 24]
        """
        try:
            parts = pattern_str.strip().split('*')
            layers = []
            
            if len(parts) == 1:
                # Single layer
                layers.append(int(parts[0]))
            else:
                # Multiple layers with multiplication
                base = int(parts[0])
                layers.append(base)
                
                current = base
                for multiplier_str in parts[1:]:
                    multiplier = int(multiplier_str)
                    current = current * multiplier
                    layers.append(current)
            
            return layers
        except ValueError:
            raise ValueError("Invalid pattern format. Use format like '7*1', '5*2', or '4*3*2'")
    
    def calculate_layer_points(self, layer_config):
        """
        Calculate point positions for each layer
        Returns list of layers, each containing list of (x, y) coordinates
        """
        layers = []
        max_radius = min(self.canvas_size // 2 - 50, 250)  # Leave margin
        
        for layer_idx, point_count in enumerate(layer_config):
            if point_count == 0:
                continue
                
            # Calculate radius for this layer (inner layers have smaller radius)
            if len(layer_config) == 1:
                radius = max_radius * 0.8
            else:
                radius = max_radius * (0.3 + 0.5 * layer_idx / (len(layer_config) - 1))
            
            points = []
            for i in range(point_count):
                angle = 2 * math.pi * i / point_count - math.pi / 2  # Start from top
                x = self.center_x + radius * math.cos(angle)
                y = self.center_y + radius * math.sin(angle)
                points.append((x, y))
            
            layers.append({
                'points': points,
                'radius': radius,
                'point_count': point_count
            })
        
        return layers
    
    def create_point_mappings(self, layers):
        """
        Create mappings between layers based on divisibility rule
        """
        mappings = []
        
        for i in range(len(layers) - 1):
            inner_layer = layers[i]
            outer_layer = layers[i + 1]
            
            inner_count = inner_layer['point_count']
            outer_count = outer_layer['point_count']
            
            # Check divisibility
            if outer_count % inner_count != 0:
                continue
            
            points_per_inner = outer_count // inner_count
            layer_mappings = []
            
            for inner_idx in range(inner_count):
                mapped_points = []
                for j in range(points_per_inner):
                    outer_idx = (inner_idx * points_per_inner + j) % outer_count
                    mapped_points.append(outer_idx)
                layer_mappings.append(mapped_points)
            
            mappings.append({
                'inner_layer': i,
                'outer_layer': i + 1,
                'mappings': layer_mappings
            })
        
        return mappings
    
    def draw_construction_lines(self, layers, mappings):
        """Draw construction/guide lines between mapped points"""
        for mapping in mappings:
            inner_layer = layers[mapping['inner_layer']]
            outer_layer = layers[mapping['outer_layer']]
            
            for inner_idx, outer_indices in enumerate(mapping['mappings']):
                inner_point = inner_layer['points'][inner_idx]
                
                for outer_idx in outer_indices:
                    outer_point = outer_layer['points'][outer_idx]
                    self.canvas.create_line(
                        inner_point[0], inner_point[1],
                        outer_point[0], outer_point[1],
                        fill="gray", width=1, dash=(2, 2)
                    )
    
    def draw_straight_curve(self, p1, p2, color, width):
        """Draw straight line between two points"""
        self.canvas.create_line(p1[0], p1[1], p2[0], p2[1], 
                               fill=color, width=width, smooth=True)
    
    def draw_arc_curve(self, p1, p2, color, width):
        """Draw arc curve between two points"""
        # Calculate control point for arc
        mid_x = (p1[0] + p2[0]) / 2
        mid_y = (p1[1] + p2[1]) / 2
        
        # Calculate perpendicular direction
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = math.sqrt(dx*dx + dy*dy)
        
        if length > 0:
            # Normalize and rotate 90 degrees
            perp_x = -dy / length
            perp_y = dx / length
            
            # Control point offset
            offset = length * 0.2 * self.curve_smoothness.get()
            ctrl_x = mid_x + perp_x * offset
            ctrl_y = mid_y + perp_y * offset
            
            # Create smooth curve using multiple line segments
            steps = 20
            points = []
            
            for i in range(steps + 1):
                t = i / steps
                # Quadratic Bezier formula
                x = (1-t)**2 * p1[0] + 2*(1-t)*t * ctrl_x + t**2 * p2[0]
                y = (1-t)**2 * p1[1] + 2*(1-t)*t * ctrl_y + t**2 * p2[1]
                points.extend([x, y])
            
            self.canvas.create_line(points, fill=color, width=width, smooth=True)
    
    def draw_bezier_curve(self, p1, p2, color, width):
        """Draw cubic Bezier curve between two points"""
        # Calculate control points
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        
        # Control points at 1/3 and 2/3 with perpendicular offset
        ctrl1_x = p1[0] + dx * 0.3 + dy * 0.2 * self.curve_smoothness.get()
        ctrl1_y = p1[1] + dy * 0.3 - dx * 0.2 * self.curve_smoothness.get()
        
        ctrl2_x = p1[0] + dx * 0.7 - dy * 0.2 * self.curve_smoothness.get()
        ctrl2_y = p1[1] + dy * 0.7 + dx * 0.2 * self.curve_smoothness.get()
        
        # Create smooth curve
        steps = 30
        points = []
        
        for i in range(steps + 1):
            t = i / steps
            # Cubic Bezier formula
            x = (1-t)**3 * p1[0] + 3*(1-t)**2*t * ctrl1_x + 3*(1-t)*t**2 * ctrl2_x + t**3 * p2[0]
            y = (1-t)**3 * p1[1] + 3*(1-t)**2*t * ctrl1_y + 3*(1-t)*t**2 * ctrl2_y + t**3 * p2[1]
            points.extend([x, y])
        
        self.canvas.create_line(points, fill=color, width=width, smooth=True)
    
    def draw_layer_connections(self, layer, curve_type=None):
        """Draw connections within a layer"""
        points = layer['points']
        point_count = len(points)
        
        if point_count < 3:
            return
        
        # Use specified curve type or random if in randomized mode
        if curve_type is None:
            if self.randomized_mode.get():
                curve_type = random.choice(['straight', 'arc', 'bezier'])
            else:
                curve_type = self.curve_type.get()
        
        # Create symmetric pattern connections
        # Connect each point to points that create symmetric patterns
        for i in range(point_count):
            # Connect to point on opposite side for symmetric patterns
            if point_count >= 4:
                # Skip immediate neighbors, connect to create interesting patterns
                next_point = (i + point_count // 2) % point_count
                p1 = points[i]
                p2 = points[next_point]
                
                # Draw curve based on type
                if curve_type == 'straight':
                    self.draw_straight_curve(p1, p2, self.line_color, self.line_thickness.get())
                elif curve_type == 'arc':
                    self.draw_arc_curve(p1, p2, self.line_color, self.line_thickness.get())
                elif curve_type == 'bezier':
                    self.draw_bezier_curve(p1, p2, self.line_color, self.line_thickness.get())
            
            # For smaller point counts or additional connections
            if point_count >= 6:
                # Connect to points that create star-like patterns
                offset = point_count // 3
                next_point = (i + offset) % point_count
                p1 = points[i]
                p2 = points[next_point]
                
                if curve_type == 'straight':
                    self.draw_straight_curve(p1, p2, self.line_color, self.line_thickness.get())
                elif curve_type == 'arc':
                    self.draw_arc_curve(p1, p2, self.line_color, self.line_thickness.get())
                elif curve_type == 'bezier':
                    self.draw_bezier_curve(p1, p2, self.line_color, self.line_thickness.get())
    
    def draw_points(self, layers):
        """Draw the actual dots/points"""
        dot_size = self.dot_size.get()
        
        for layer in layers:
            for point in layer['points']:
                x, y = point
                self.canvas.create_oval(
                    x - dot_size//2, y - dot_size//2,
                    x + dot_size//2, y + dot_size//2,
                    fill=self.dot_color, outline=self.dot_color
                )
    
    def generate_pattern(self):
        """Main function to generate the Kolam pattern"""
        try:
            # Parse input
            pattern_str = self.pattern_entry.get().strip()
            if not pattern_str:
                messagebox.showerror("Error", "Please enter a pattern")
                return
            
            layer_config = self.parse_pattern_input(pattern_str)
            self.status_var.set(f"Generating pattern for layers: {layer_config}")
            
            # Calculate layer points
            self.layers = self.calculate_layer_points(layer_config)
            mappings = self.create_point_mappings(self.layers)
            
            # Clear canvas
            self.clear_canvas()
            
            if self.step_by_step.get():
                # Setup step-by-step mode
                self.current_step = 0
                self.total_steps = len(self.layers) + (1 if self.show_construction.get() else 0)
                self.step_frame.pack(fill="x", pady=(10, 0))
                self.update_step_display()
            else:
                # Generate complete pattern
                self.step_frame.pack_forget()
                self.draw_complete_pattern(mappings)
            
            self.status_var.set(f"Pattern generated successfully for: {pattern_str}")
            
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def draw_complete_pattern(self, mappings):
        """Draw the complete pattern at once"""
        # Draw construction lines if enabled
        if self.show_construction.get():
            self.draw_construction_lines(self.layers, mappings)
        
        # Draw connections for each layer
        for layer in self.layers:
            self.draw_layer_connections(layer)
        
        # Draw points on top
        self.draw_points(self.layers)
    
    def update_step_display(self):
        """Update step-by-step display"""
        if not hasattr(self, 'layers') or not self.layers:
            return
        
        self.step_label.config(text=f"Step: {self.current_step}/{self.total_steps}")
        
        # Clear canvas
        self.canvas.delete("all")
        
        # Calculate what to show based on current step
        if self.current_step == 0:
            # Show nothing or just center
            pass
        else:
            step_index = self.current_step - 1
            
            # Show construction lines if enabled and it's the first step
            if self.show_construction.get() and step_index == 0:
                mappings = self.create_point_mappings(self.layers)
                self.draw_construction_lines(self.layers, mappings)
            
            # Show layers progressively
            construction_offset = 1 if self.show_construction.get() else 0
            layers_to_show = step_index - construction_offset + 1
            
            if layers_to_show > 0:
                # Draw connections for visible layers
                for i in range(min(layers_to_show, len(self.layers))):
                    self.draw_layer_connections(self.layers[i])
                
                # Draw points for visible layers
                visible_layers = self.layers[:min(layers_to_show, len(self.layers))]
                self.draw_points(visible_layers)
    
    def prev_step(self):
        """Go to previous step"""
        if self.current_step > 0:
            self.current_step -= 1
            self.update_step_display()
    
    def next_step(self):
        """Go to next step"""
        if self.current_step < self.total_steps:
            self.current_step += 1
            self.update_step_display()
    
    def clear_canvas(self):
        """Clear the canvas"""
        self.canvas.delete("all")
        self.status_var.set("Canvas cleared")
    
    def save_image(self):
        """Save the current pattern as PNG image"""
        try:
            # Create high-resolution image
            scale_factor = 2  # For high resolution
            img_size = self.canvas_size * scale_factor
            
            # Create PIL image
            img = Image.new('RGB', (img_size, img_size), 'white')
            draw = ImageDraw.Draw(img)
            
            if not hasattr(self, 'layers') or not self.layers:
                messagebox.showwarning("Warning", "No pattern to save. Generate a pattern first.")
                return
            
            # Scale all coordinates
            scaled_center_x = (self.center_x * scale_factor)
            scaled_center_y = (self.center_y * scale_factor)
            
            # Recreate pattern on PIL image
            scaled_layers = []
            for layer in self.layers:
                scaled_points = []
                for x, y in layer['points']:
                    scaled_x = x * scale_factor
                    scaled_y = y * scale_factor
                    scaled_points.append((scaled_x, scaled_y))
                scaled_layers.append({
                    'points': scaled_points,
                    'radius': layer['radius'] * scale_factor,
                    'point_count': layer['point_count']
                })
            
            # Draw connections
            for layer in scaled_layers:
                points = layer['points']
                point_count = len(points)
                
                if point_count >= 4:
                    for i in range(point_count):
                        next_point = (i + point_count // 2) % point_count
                        p1 = points[i]
                        p2 = points[next_point]
                        draw.line([p1, p2], fill=self.line_color, 
                                width=self.line_thickness.get() * scale_factor)
                
                if point_count >= 6:
                    offset = point_count // 3
                    for i in range(point_count):
                        next_point = (i + offset) % point_count
                        p1 = points[i]
                        p2 = points[next_point]
                        draw.line([p1, p2], fill=self.line_color, 
                                width=self.line_thickness.get() * scale_factor)
            
            # Draw points
            dot_size = self.dot_size.get() * scale_factor
            for layer in scaled_layers:
                for point in layer['points']:
                    x, y = point
                    draw.ellipse([x - dot_size//2, y - dot_size//2, 
                                x + dot_size//2, y + dot_size//2], 
                               fill=self.dot_color)
            
            # Save file
            filename = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                title="Save Kolam Pattern"
            )
            
            if filename:
                img.save(filename, "PNG", quality=95)
                self.status_var.set(f"Pattern saved as {filename}")
                messagebox.showinfo("Success", f"Pattern saved successfully as {filename}")
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save image: {str(e)}")

def main():
    root = tk.Tk()
    app = KolamGenerator(root)
    root.mainloop()

if __name__ == "__main__":
    main()