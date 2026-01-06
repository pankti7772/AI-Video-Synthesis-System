import os
import subprocess
import textwrap

class SceneGenerator:
    def __init__(self, blueprint, output_dir="output"):
        self.blueprint = blueprint
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _escape_text(self, text):
        """Escape special characters for Python strings."""
        if not isinstance(text, str):
            text = str(text)
        return text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ').replace("'", "\\'")

    def _wrap_text(self, text, width=55):
        """Wrap text into multiple lines for display."""
        text = self._escape_text(text)
        lines = textwrap.wrap(text, width)
        return '\\n'.join(lines)

    def generate_manim_script(self, filename="generated_scene.py"):
        """Writes a Python file with audio-synchronized Manim animations."""
        
        colors = ["#4fc3f7", "#81c784", "#fff176", "#ffb74d", "#f06292", "#7986cb", "#4db6ac", "#ff8a65"]
        
        script_content = '''
from manim import *
import textwrap

config.background_color = "#0d1117"
config.frame_width = 16
config.frame_height = 9

class GeneratedVideo(Scene):
    def construct(self):
        Text.set_default(font="Arial")
        
'''
        
        for i, item in enumerate(self.blueprint):
            anim_type = item.get('type', 'Highlight')
            heading = self._escape_text(item.get('heading', 'Scene'))
            elements = item.get('elements', [])
            narration = item.get('narration', '')
            duration = item.get('duration', 5.0)
            color = colors[i % len(colors)]
            
            # Full narration wrapped for subtitle
            wrapped_narration = self._wrap_text(narration, 70)
            
            script_content += f"\n        # === Scene {i}: {anim_type} (Duration: {duration:.1f}s) ===\n"
            
            if anim_type == "TitleScene":
                title_text = self._escape_text(item.get('text', 'Video'))
                script_content += f'''
        # Title Scene
        title = Text("{title_text}", font_size=56, color="{color}")
        if title.width > 13:
            title.scale(13 / title.width)
        subtitle = Text("A Deep Dive", font_size=28, color=GRAY_A).next_to(title, DOWN, buff=0.4)
        
        self.play(Write(title, run_time=1.5))
        self.play(FadeIn(subtitle, shift=UP*0.2))
        self.wait({max(duration - 2, 1):.1f})
        self.play(FadeOut(title, shift=UP), FadeOut(subtitle, shift=UP))
'''
            
            elif anim_type == "Flowchart":
                # Full element labels
                node_labels = [self._escape_text(str(e)) for e in elements[:5]]
                if not node_labels:
                    node_labels = ["Step 1", "Step 2", "Step 3"]
                num_nodes = len(node_labels)
                wait_time = max(duration - num_nodes * 0.7, 2)
                
                script_content += f'''
        # Flowchart: {heading}
        header = Text("{heading}", font_size=32, color=WHITE).to_edge(UP, buff=0.5)
        if header.width > 14:
            header.scale(14 / header.width)
        self.play(Write(header))
        
        # Full narration subtitle
        narr = Text("{wrapped_narration}", font_size=18, color=GRAY_A, line_spacing=1.2)
        if narr.width > 14:
            narr.scale(14 / narr.width)
        narr.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(narr))
        
        # Flowchart with full labels
        node_labels = {repr(node_labels)}
        nodes = []
        num_nodes = len(node_labels)
        box_width = min(3.0, 12 / max(num_nodes, 1))
        spacing = box_width + 0.6
        start_x = -spacing * (num_nodes - 1) / 2
        
        for idx, label in enumerate(node_labels):
            box = RoundedRectangle(corner_radius=0.2, width=box_width, height=1.0, 
                                   color="{color}", fill_opacity=0.5, stroke_width=2)
            box.move_to([start_x + idx * spacing, 0.5, 0])
            txt = Text(str(label), font_size=18, color=WHITE)
            if txt.width > box_width - 0.4:
                txt.scale((box_width - 0.4) / txt.width)
            txt.move_to(box)
            nodes.append(VGroup(box, txt))
        
        for node in nodes:
            self.play(FadeIn(node, scale=0.9), run_time=0.4)
        
        arrows = []
        for idx in range(len(nodes) - 1):
            arr = Arrow(nodes[idx].get_right(), nodes[idx+1].get_left(), 
                       buff=0.1, color=YELLOW_C, stroke_width=3)
            arrows.append(arr)
            self.play(GrowArrow(arr), run_time=0.3)
        
        self.wait({wait_time:.1f})
        self.play(FadeOut(VGroup(header, narr, *nodes, *arrows)))
'''
            
            elif anim_type == "Comparison":
                left = self._escape_text(str(elements[0])) if len(elements) > 0 else "Option A"
                right = self._escape_text(str(elements[1])) if len(elements) > 1 else "Option B"
                
                script_content += f'''
        # Comparison: {heading}
        header = Text("{heading}", font_size=32, color=WHITE).to_edge(UP, buff=0.5)
        if header.width > 14:
            header.scale(14 / header.width)
        self.play(Write(header))
        
        narr = Text("{wrapped_narration}", font_size=18, color=GRAY_A, line_spacing=1.2)
        if narr.width > 14:
            narr.scale(14 / narr.width)
        narr.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(narr))
        
        # Left box with FULL text
        left_box = RoundedRectangle(width=5, height=2.5, corner_radius=0.25, 
                                     color=BLUE_C, fill_opacity=0.4, stroke_width=2)
        left_box.shift(LEFT * 4)
        left_txt = Text("{left}", font_size=22, color=BLUE_B)
        if left_txt.width > 4.5:
            left_txt.scale(4.5 / left_txt.width)
        left_txt.move_to(left_box)
        
        # Right box with FULL text
        right_box = RoundedRectangle(width=5, height=2.5, corner_radius=0.25, 
                                      color=GREEN_C, fill_opacity=0.4, stroke_width=2)
        right_box.shift(RIGHT * 4)
        right_txt = Text("{right}", font_size=22, color=GREEN_B)
        if right_txt.width > 4.5:
            right_txt.scale(4.5 / right_txt.width)
        right_txt.move_to(right_box)
        
        vs = Text("VS", font_size=36, color=YELLOW_C)
        
        self.play(FadeIn(left_box), Write(left_txt))
        self.play(FadeIn(vs))
        self.play(FadeIn(right_box), Write(right_txt))
        self.wait({max(duration - 3, 2):.1f})
        self.play(FadeOut(VGroup(header, narr, left_box, left_txt, right_box, right_txt, vs)))
'''
            
            elif anim_type == "BulletList":
                items = [self._escape_text(str(e)) for e in elements[:6]]
                if not items:
                    items = ["Point 1", "Point 2", "Point 3"]
                    
                script_content += f'''
        # Bullet List: {heading}
        header = Text("{heading}", font_size=32, color=WHITE).to_edge(UP, buff=0.5)
        if header.width > 14:
            header.scale(14 / header.width)
        self.play(Write(header))
        
        items = {repr(items)}
        bullets = VGroup()
        start_y = 2.0
        
        for idx, item in enumerate(items):
            bullet = Text(f"• {{item}}", font_size=22, color="{color}")
            if bullet.width > 12:
                bullet.scale(12 / bullet.width)
            bullet.move_to([-5, start_y - idx * 0.7, 0], aligned_edge=LEFT)
            bullets.add(bullet)
        
        for bullet in bullets:
            self.play(FadeIn(bullet, shift=RIGHT*0.2), run_time=0.35)
        
        # Narration at bottom
        narr = Text("{wrapped_narration}", font_size=18, color=GRAY_A, line_spacing=1.2)
        if narr.width > 14:
            narr.scale(14 / narr.width)
        narr.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(narr))
        
        self.wait({max(duration - len(items) * 0.35 - 1, 2):.1f})
        self.play(FadeOut(VGroup(header, bullets, narr)))
'''
            
            elif anim_type == "CodeBlock":
                code = self._escape_text(str(elements[0])) if elements else "# Code example"
                
                script_content += f'''
        # Code Block: {heading}
        header = Text("{heading}", font_size=32, color=WHITE).to_edge(UP, buff=0.5)
        if header.width > 14:
            header.scale(14 / header.width)
        self.play(Write(header))
        
        code_bg = RoundedRectangle(width=12, height=3, corner_radius=0.2, 
                                    color=DARK_GRAY, fill_opacity=0.95, stroke_width=1)
        code_bg.move_to(UP * 0.3)
        code_txt = Text("{code}", font_size=20, color=GREEN_A)
        if code_txt.width > 11:
            code_txt.scale(11 / code_txt.width)
        code_txt.move_to(code_bg)
        
        narr = Text("{wrapped_narration}", font_size=18, color=GRAY_A, line_spacing=1.2)
        if narr.width > 14:
            narr.scale(14 / narr.width)
        narr.to_edge(DOWN, buff=0.5)
        
        self.play(FadeIn(code_bg))
        self.play(Write(code_txt))
        self.play(FadeIn(narr))
        self.wait({max(duration - 2.5, 2):.1f})
        self.play(FadeOut(VGroup(header, code_bg, code_txt, narr)))
'''
            
            elif anim_type == "Diagram":
                center = self._escape_text(str(elements[0])) if elements else "Core"
                sats = [self._escape_text(str(e)) for e in elements[1:5]] if len(elements) > 1 else ["A", "B", "C"]
                num_sats = len(sats)
                wait_time = max(duration - num_sats * 0.3 - 1.5, 2)
                
                script_content += f'''
        # Diagram: {heading}
        header = Text("{heading}", font_size=32, color=WHITE).to_edge(UP, buff=0.5)
        if header.width > 14:
            header.scale(14 / header.width)
        self.play(Write(header))
        
        narr = Text("{wrapped_narration}", font_size=18, color=GRAY_A, line_spacing=1.2)
        if narr.width > 14:
            narr.scale(14 / narr.width)
        narr.to_edge(DOWN, buff=0.5)
        self.play(FadeIn(narr))
        
        # Center with FULL label
        center_circle = Circle(radius=1.0, color="{color}", fill_opacity=0.5, stroke_width=2)
        center_circle.move_to(UP * 0.3)
        center_txt = Text("{center}", font_size=18, color=WHITE)
        if center_txt.width > 1.6:
            center_txt.scale(1.6 / center_txt.width)
        center_txt.move_to(center_circle)
        
        sat_labels = {repr(sats)}
        satellites = []
        num_sats = len(sat_labels)
        for idx, label in enumerate(sat_labels):
            angle = (360 / max(num_sats, 1)) * idx - 90
            sat = Circle(radius=0.6, color=GRAY_B, fill_opacity=0.4, stroke_width=1)
            pos = center_circle.get_center() + 2.5 * np.array([
                np.cos(angle * DEGREES), np.sin(angle * DEGREES), 0
            ])
            sat.move_to(pos)
            sat_txt = Text(str(label), font_size=14, color=WHITE)
            if sat_txt.width > 1.0:
                sat_txt.scale(1.0 / sat_txt.width)
            sat_txt.move_to(sat)
            line = Line(center_circle.get_center(), sat.get_center(), color=GRAY, stroke_width=1)
            satellites.append(VGroup(line, sat, sat_txt))
        
        self.play(FadeIn(center_circle), Write(center_txt))
        for sat in satellites:
            self.play(FadeIn(sat), run_time=0.3)
        
        self.wait({wait_time:.1f})
        self.play(FadeOut(VGroup(header, narr, center_circle, center_txt, *satellites)))
'''
            
            else:  # Highlight - FULL narration display
                script_content += f'''
        # Highlight: {heading}
        header = Text("{heading}", font_size=40, color="{color}")
        if header.width > 13:
            header.scale(13 / header.width)
        header.move_to(UP * 2)
        
        # FULL narration prominently displayed
        narr = Text("{wrapped_narration}", font_size=24, color=GRAY_A, line_spacing=1.4)
        if narr.width > 13:
            narr.scale(13 / narr.width)
        narr.next_to(header, DOWN, buff=0.8)
        
        self.play(Write(header, run_time=1))
        self.play(FadeIn(narr, shift=UP*0.2))
        self.wait({max(duration - 1.5, 2):.1f})
        self.play(FadeOut(header), FadeOut(narr))
'''
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(script_content)
        
        return filename

    def render(self, quality="m"):
        """Render the video."""
        script_file = self.generate_manim_script()
        print(f"Generated Manim script: {script_file}")
        
        cmd = ["manim", f"-q{quality}", script_file, "GeneratedVideo", "--media_dir", self.output_dir]
        
        print(f"Executing: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print("Manim Error:")
            print(result.stderr)
            raise RuntimeError("Manim render failed")
        else:
            print("Manim Render Success!")
            print(result.stdout)
            return os.path.join(self.output_dir, "videos", "generated_scene")
