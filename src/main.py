#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

import sys, random, subprocess
from gi.repository import Gtk, Adw, Gdk, GObject
import gettext

_ = gettext.gettext

SHAPES = ['circle', 'square', 'triangle', 'rectangle', 'star', 'heart']
COLORS = ['red', 'blue', 'green', 'yellow', 'purple', 'orange']

class SoundPlayer:
    @staticmethod
    def play_success(): 
        try: subprocess.Popen(['play', '-n', 'synth', '0.5', 'sine', '800'])
        except: pass
    
    @staticmethod
    def play_celebration():
        try: subprocess.Popen(['play', '-n', 'synth', '1.0', 'sine', '523,659,784'])
        except: pass

class ShapeDrawingArea(Gtk.DrawingArea):
    def __init__(self, shape, color, size=100):
        super().__init__()
        self.shape = shape
        self.color = color
        self.size = size
        self.set_size_request(size, size)
        self.set_draw_func(self._draw_shape)
    
    def _draw_shape(self, area, cr, width, height, user_data):
        cr.set_source_rgb(*self._get_color_rgb(self.color))
        
        center_x, center_y = width // 2, height // 2
        size = min(width, height) * 0.8 // 2
        
        if self.shape == 'circle':
            cr.arc(center_x, center_y, size // 2, 0, 2 * 3.14159)
        elif self.shape == 'square':
            cr.rectangle(center_x - size//2, center_y - size//2, size, size)
        elif self.shape == 'triangle':
            cr.move_to(center_x, center_y - size//2)
            cr.line_to(center_x - size//2, center_y + size//2)
            cr.line_to(center_x + size//2, center_y + size//2)
            cr.close_path()
        elif self.shape == 'rectangle':
            cr.rectangle(center_x - size//1.5, center_y - size//3, size*1.3, size*0.6)
        elif self.shape == 'star':
            # Simple 5-point star
            for i in range(5):
                angle = i * 2 * 3.14159 / 5 - 3.14159 / 2
                outer_x = center_x + size//2 * 0.8 * (1 if i == 0 else 0.8) * (1 if i % 2 == 0 else 0.4) * 1.2
                outer_y = center_y + size//2 * 0.8 * (0 if i == 0 else 0.6 if i == 1 else 0.6 if i == 4 else -0.2) * 1.2
                if i == 0: cr.move_to(center_x, center_y - size//2)
                else: cr.line_to(outer_x, outer_y)
            cr.close_path()
        elif self.shape == 'heart':
            # Simplified heart shape
            cr.arc(center_x - size//4, center_y - size//4, size//4, 0, 2 * 3.14159)
            cr.arc(center_x + size//4, center_y - size//4, size//4, 0, 2 * 3.14159)
        
        cr.fill()
    
    def _get_color_rgb(self, color):
        colors = {
            'red': (1, 0, 0), 'blue': (0, 0, 1), 'green': (0, 1, 0),
            'yellow': (1, 1, 0), 'purple': (0.5, 0, 0.5), 'orange': (1, 0.5, 0)
        }
        return colors.get(color, (0, 0, 0))

class SortingGame(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        self.score = 0
        self.total = 0
        self._setup_ui()
        self._new_round()
    
    def _setup_ui(self):
        # Instructions
        self.instruction = Gtk.Label()
        self.instruction.add_css_class("instruction")
        self.append(self.instruction)
        
        # Score
        self.score_label = Gtk.Label()
        self.score_label.add_css_class("score")
        self.append(self.score_label)
        
        # Source shapes
        source_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        source_box.set_halign(Gtk.Align.CENTER)
        self.append(source_box)
        
        self.source_shapes = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        source_box.append(self.source_shapes)
        
        # Target areas
        target_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        target_box.set_halign(Gtk.Align.CENTER)
        self.append(target_box)
        
        self.targets = []
        for i in range(3):
            target = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            target.add_css_class("target-area")
            target.set_size_request(120, 150)
            
            label = Gtk.Label()
            label.add_css_class("target-label")
            target.append(label)
            
            drop_zone = Gtk.Box()
            drop_zone.set_size_request(100, 100)
            drop_zone.add_css_class("drop-zone")
            target.append(drop_zone)
            
            target_box.append(target)
            self.targets.append({'box': target, 'label': label, 'zone': drop_zone, 'items': []})
        
        # Next button
        self.next_button = Gtk.Button.new_with_label(_("Next Round"))
        self.next_button.set_size_request(-1, 60)
        self.next_button.add_css_class("suggested-action")
        self.next_button.connect('clicked', lambda b: self._new_round())
        self.append(self.next_button)
    
    def _new_round(self):
        self.total += 1
        
        # Clear previous round
        child = self.source_shapes.get_first_child()
        while child:
            next_child = child.get_next_sibling()
            self.source_shapes.remove(child)
            child = next_child
        
        for target in self.targets:
            target['items'] = []
            child = target['zone'].get_first_child()
            while child:
                next_child = child.get_next_sibling()
                target['zone'].remove(child)
                child = next_child
        
        # Choose sorting criteria
        criteria = random.choice(['color', 'shape'])
        
        if criteria == 'color':
            target_colors = random.sample(COLORS, 3)
            source_items = []
            for color in target_colors:
                for _ in range(2):
                    source_items.append({'shape': random.choice(SHAPES), 'color': color})
            
            for i, target in enumerate(self.targets):
                target['criteria'] = target_colors[i]
                target['type'] = 'color'
                target['label'].set_markup(f"<span size='18000' weight='bold' color='{target_colors[i]}'>{target_colors[i].title()}</span>")
            
            self.instruction.set_markup(f"<span size='24000' weight='bold'>{_('Sort by COLOR!')}</span>")
        
        else:  # shape
            target_shapes = random.sample(SHAPES, 3)
            source_items = []
            for shape in target_shapes:
                for _ in range(2):
                    source_items.append({'shape': shape, 'color': random.choice(COLORS)})
            
            for i, target in enumerate(self.targets):
                target['criteria'] = target_shapes[i]
                target['type'] = 'shape'
                target['label'].set_markup(f"<span size='18000' weight='bold'>{target_shapes[i].title()}</span>")
            
            self.instruction.set_markup(f"<span size='24000' weight='bold'>{_('Sort by SHAPE!')}</span>")
        
        random.shuffle(source_items)
        
        # Create draggable shapes
        for item in source_items:
            button = Gtk.Button()
            button.set_size_request(80, 80)
            button.add_css_class("shape-button")
            
            shape_area = ShapeDrawingArea(item['shape'], item['color'], 70)
            button.set_child(shape_area)
            button.item_data = item
            button.connect('clicked', lambda b, item=item: self._on_shape_clicked(item))
            
            self.source_shapes.append(button)
        
        self._update_score()
    
    def _on_shape_clicked(self, item):
        # Simple click-to-sort (not drag-and-drop for simplicity)
        # Show selection dialog
        dialog = Gtk.Dialog(title=_("Where does this go?"), parent=self.get_root())
        dialog.set_modal(True)
        
        content = dialog.get_content_area()
        
        instruction = Gtk.Label()
        instruction.set_markup(f"<span size='20000'>{_('Click the right category:')}</span>")
        content.append(instruction)
        
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        button_box.set_halign(Gtk.Align.CENTER)
        content.append(button_box)
        
        for target in self.targets:
            btn = Gtk.Button.new_with_label(target['criteria'].title())
            btn.set_size_request(100, 60)
            btn.target_data = target
            btn.connect('clicked', lambda b, t=target: self._sort_item(item, t, dialog))
            button_box.append(btn)
        
        dialog.present()
    
    def _sort_item(self, item, target, dialog):
        dialog.close()
        
        # Check if correct
        correct = ((target['type'] == 'color' and item['color'] == target['criteria']) or 
                  (target['type'] == 'shape' and item['shape'] == target['criteria']))
        
        if correct:
            SoundPlayer.play_success()
            self.score += 1
            
            # Add to target zone
            shape_area = ShapeDrawingArea(item['shape'], item['color'], 50)
            target['zone'].append(shape_area)
            target['items'].append(item)
            
            # Remove from source
            child = self.source_shapes.get_first_child()
            while child:
                if hasattr(child, 'item_data') and child.item_data == item:
                    self.source_shapes.remove(child)
                    break
                child = child.get_next_sibling()
        
        self._update_score()
        
        # Check if round complete
        if self.source_shapes.get_first_child() is None:
            SoundPlayer.play_celebration()
    
    def _update_score(self):
        self.score_label.set_markup(f"<span size='20000' weight='bold'>{_('Score')}: {self.score}/{self.total * 6}</span>")

class ShapeColorWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title(_("Shape & Color Game"))
        self.set_default_size(900, 700)
        self._setup_ui()
    
    def _setup_ui(self):
        header = Adw.HeaderBar()
        self.set_titlebar(header)
        
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        
        title = Gtk.Label()
        title.set_markup(f"<span size='36000' weight='bold'>{_('Shape & Color Game!')}</span>")
        title.add_css_class("title-1")
        main_box.append(title)
        
        game = SortingGame()
        main_box.append(game)
        
        self.set_content(main_box)

class ShapeColorApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.example.formspelet")
        self.connect("activate", self._on_activate)
    
    def _on_activate(self, app):
        window = ShapeColorWindow(self)
        window.present()
        self._load_css()
    
    def _load_css(self):
        css = """
        * { font-size: 16px; font-weight: 500; }
        .title-1 { font-size: 36px; font-weight: 700; color: #1976D2; }
        .instruction { font-size: 24px; font-weight: 600; color: #1976D2; }
        .score { font-size: 20px; font-weight: 600; color: #4CAF50; }
        .target-label { font-size: 18px; font-weight: 600; }
        .target-area { background: #F5F5F5; border: 3px solid #E0E0E0; border-radius: 12px; padding: 10px; }
        .drop-zone { background: #FAFAFA; border: 2px dashed #BDBDBD; border-radius: 8px; }
        .shape-button { background: #FFFFFF; border: 3px solid #E0E0E0; border-radius: 8px; }
        .shape-button:hover { transform: scale(1.05); }
        button { min-height: 60px; font-size: 18px; font-weight: 600; }
        """
        
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

def main():
    app = ShapeColorApp()
    app.run(sys.argv)

if __name__ == "__main__":
    main()