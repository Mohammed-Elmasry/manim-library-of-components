# /home/mohammed/PycharmProjects/manim-content-development/demo.py

from manim import *
from manim_slides.slide import Slide
from components.datastructures.LinkedList import LinkedList, Theme


class TestPointerDirections(Slide):
    """
    A scene for demonstrating the directional pointer functionality of the
    encapsulated LinkedList class.
    """

    def construct(self):
        """The main method that directs the LinkedList component."""

        title = Text("Directional Pointer Demo", font_size=48).to_edge(UP)
        self.play(Write(title))
        self.next_slide()

        # 1. Create a list component.
        linked_list = LinkedList("A", "B", "C", "D", "E", scale=0.4).center()
        self.play(Create(linked_list))
        self.next_slide()

        # 2. Create a 'slow' pointer from below the list.
        self.play(title.animate.become(Text("Create Pointer from Below", font_size=48).to_edge(UP)))
        self.play(linked_list.set_ptr("slow", 0, color=ORANGE, direction=DOWN))
        self.next_slide()

        # 3. Create a 'fast' pointer from above the list (default direction).
        self.play(title.animate.become(Text("Create Pointer from Above", font_size=48).to_edge(UP)))
        self.play(linked_list.set_ptr("fast", 2, color=PINK))
        self.next_slide()

        # 4. Move both pointers.
        self.play(title.animate.become(Text("Move Both Pointers", font_size=48).to_edge(UP)))
        self.play(
            linked_list.set_ptr("slow", 1),
            linked_list.set_ptr("fast", 4)
        )
        self.next_slide()

        # 5. Test that both pointers re-align correctly during a structural change.
        self.play(title.animate.become(Text("Pointers Re-align on Prepend", font_size=48).to_edge(UP)))
        self.play(linked_list.prepend("Z"))
        self.next_slide()

        # 6. Remove the pointers by name.
        self.play(title.animate.become(Text("Remove Pointers", font_size=48).to_edge(UP)))
        self.play(
            linked_list.remove_ptr("slow"),
            linked_list.remove_ptr("fast")
        )
        self.next_slide()

        # --- Cleanup ---
        self.play(FadeOut(linked_list, title))
        self.wait()