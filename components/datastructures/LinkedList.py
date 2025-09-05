# /home/mohammed/PycharmProjects/manim-content-development/components/datastructures/LinkedList.py

from manim import *


# --- A Theme class for consistent styling ---
class Theme:
    NODE_COLOR = BLUE_C
    POINTER_COLOR = GREEN_C
    ARROW_COLOR = YELLOW
    NULL_COLOR = RED_C


# --- The Node class remains simple and unaware of the overall scale ---
class Node(VGroup):
    """
    A Mobject representing a single node. It is responsible
    for creating and holding the visual arrow that points to the next node.
    """

    def __init__(self, data, **kwargs):
        super().__init__(**kwargs)
        self.data = data
        self.next_node = None  # Logical link
        self.arrow = None  # Visual link (the Arrow mobject)

        # Visual components for the node itself
        self.data_box = Rectangle(width=1.5, height=1.5, color=Theme.NODE_COLOR)
        self.pointer_box = Rectangle(width=1.5, height=1.5, color=Theme.POINTER_COLOR).next_to(self.data_box, RIGHT,
                                                                                               buff=0)
        self.data_label = Text(str(self.data)).move_to(self.data_box.get_center())

        self.add(self.data_box, self.pointer_box, self.data_label)

    def get_pointer_anchor(self):
        """Returns the center of the pointer box, useful for starting arrows."""
        return self.pointer_box.get_center()

    def link_to(self, target_node):
        """Creates the logical and visual link, but does not animate it."""
        self.next_node = target_node
        if target_node:
            self.arrow = Arrow(
                self.get_pointer_anchor(),
                target_node.get_left(),
                buff=0.1,
                color=Theme.ARROW_COLOR
            )
        return self.arrow


# --- REFACTORED: The LinkedList now supports multiple, named pointers ---
class LinkedList(VGroup):
    """
    An encapsulated Mobject that manages its own state and provides
    methods that return a single animation to reconcile its visual state.
    """

    def __init__(self, *data_values, scale=1.0, buff=1.5, **kwargs):
        super().__init__(**kwargs)
        self.data_values = list(data_values)
        self.scale_value = scale
        self.buff = buff
        self.pointers = {}  # A dictionary to hold named pointers and their state

        # 1. Create Node mobjects
        self.nodes = VGroup(*[Node(val) for val in self.data_values])
        self.arrows = VGroup()

        # 2. Create a dedicated VGroup for the list's structure
        structure_components = VGroup()

        if self.nodes:
            self.nodes.arrange(RIGHT, buff=self.buff)
            for i in range(len(self.nodes) - 1):
                arrow = self.nodes[i].link_to(self.nodes[i + 1])
                self.arrows.add(arrow)

            last_node = self.last_node()
            self.null_text = Text("NULL", font_size=36, color=Theme.NULL_COLOR)
            self.null_text.next_to(last_node, RIGHT, buff=self.buff / 2)
            self.null_arrow = Arrow(
                last_node.get_pointer_anchor(),
                self.null_text.get_left(),
                buff=0.1,
                color=Theme.NULL_COLOR
            )
            structure_components.add(self.nodes, self.arrows, self.null_text, self.null_arrow)
        else:  # Handle empty list
            self.null_text = Text("NULL", font_size=36, color=Theme.NULL_COLOR)
            self.null_arrow = VGroup()
            structure_components.add(self.null_text)

        # 3. Add the structure as a single unit and scale it
        self.structure = structure_components
        self.add(self.structure)
        super().scale(self.scale_value, about_point=self.get_center())

    def scale(self, scale_factor):
        """
        Scales the list multiplicatively and returns the animation to update
        the visual state.
        """
        self.scale_value *= scale_factor
        return self._create_reconciliation_animation()

    def _create_reconciliation_animation(self):
        """
        Private helper to generate a holistic AnimationGroup that updates
        both the list structure and all active pointers simultaneously.
        """
        target_list = LinkedList(*self.data_values, scale=self.scale_value, buff=self.buff)
        target_list.move_to(self.structure)

        structure_anim = Transform(self.structure, target_list.structure)
        anims = [structure_anim]

        for name, ptr_info in self.pointers.items():
            current_ptr_mobject = ptr_info['mobject']
            target_index = ptr_info['index']
            ptr_direction = ptr_info['direction']

            if target_index >= len(target_list.data_values):
                anims.append(FadeOut(current_ptr_mobject))
                continue

            final_node = target_list.node_at(target_index)

            if np.array_equal(ptr_direction, DOWN):
                start_point = final_node.get_bottom() + DOWN * self.scale_value
                end_point = final_node.get_bottom()
                label_direction = DOWN
            else:  # Default to UP
                start_point = final_node.get_top() + UP * self.scale_value
                end_point = final_node.get_top()
                label_direction = UP

            final_arrow = Arrow(start=start_point, end=end_point, color=ptr_info['color'], buff=0.1)
            final_label = Text(ptr_info['label'], font_size=32, color=ptr_info['color']).scale(self.scale_value)
            final_label.next_to(final_arrow.get_start(), label_direction, buff=0.1 * self.scale_value)
            final_pointer_group = VGroup(final_arrow, final_label)

            anims.append(Transform(current_ptr_mobject, final_pointer_group))

        return AnimationGroup(*anims, lag_ratio=0)

    def append(self, data_value):
        """Appends data and returns the animation to update the visual state."""
        self.data_values.append(data_value)
        return self._create_reconciliation_animation()

    def prepend(self, data_value):
        """Prepends data and returns the animation to update the visual state."""
        self.data_values.insert(0, data_value)
        return self._create_reconciliation_animation()

    def insert(self, index, data_value):
        """Inserts data at an index and returns the animation to update the visual state."""
        self.data_values.insert(index, data_value)
        return self._create_reconciliation_animation()

    def remove(self, index):
        """Removes data at an index and returns the animation to update the visual state."""
        if not (0 <= index < len(self.data_values)):
            raise IndexError("Index out of bounds for remove.")
        self.data_values.pop(index)
        return self._create_reconciliation_animation()

    # --- Multi-Pointer Methods ---
    def set_ptr(self, name: str, index: int, label_text: str = None, color: ManimColor = WHITE, direction: np.ndarray = UP):
        """
        Creates or moves a named pointer to the node at the given index.
        Can be placed from UP or DOWN. Returns the animation for this action.
        """
        if not (0 <= index < len(self.data_values)):
            raise IndexError("Pointer index out of bounds.")

        target_node = self.node_at(index)
        actual_label = label_text if label_text is not None else name

        if np.array_equal(direction, DOWN):
            start_point = target_node.get_bottom() + DOWN * self.scale_value
            end_point = target_node.get_bottom()
            label_direction = DOWN
        else:  # Default to UP
            start_point = target_node.get_top() + UP * self.scale_value
            end_point = target_node.get_top()
            label_direction = UP

        target_arrow = Arrow(start=start_point, end=end_point, color=color, buff=0.1)
        target_label = Text(actual_label, font_size=32, color=color).scale(self.scale_value)
        target_label.next_to(target_arrow.get_start(), label_direction, buff=0.1 * self.scale_value)
        target_pointer_group = VGroup(target_arrow, target_label)

        if name in self.pointers:
            current_ptr_mobject = self.pointers[name]['mobject']
            self.pointers[name].update({
                'index': index, 'label': actual_label, 'color': color, 'direction': direction
            })
            return Transform(current_ptr_mobject, target_pointer_group)
        else:
            self.pointers[name] = {
                'mobject': target_pointer_group, 'index': index, 'label': actual_label,
                'color': color, 'direction': direction
            }
            self.add(target_pointer_group)
            return FadeIn(target_pointer_group)

    def remove_ptr(self, name: str):
        """
        Removes a named pointer if it exists.
        Returns the animation for this action.
        """
        if name not in self.pointers:
            return Wait(0)

        ptr_info = self.pointers.pop(name)
        return FadeOut(ptr_info['mobject'])

    def node_at(self, index):
        """Provides access to a specific node for fine-grained control."""
        if not self.nodes or not (0 <= index < len(self.nodes)):
            raise IndexError("Node index out of bounds.")
        return self.nodes[index]

    def first_node(self):
        """Returns the first node in the list."""
        if not self.nodes: return None
        return self.nodes[0]

    def last_node(self):
        """Returns the last node in the list."""
        if not self.nodes: return None
        return self.nodes[-1]