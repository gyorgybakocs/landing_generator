import json
import os
import re
import sys
import requests

from config import config

FIGMA_TOKEN = config.figma_token
FILE_KEY = "RDpLVla9qWI7mpjXbmdQCy"
CACHE_PATH = f"/app/figma/{FILE_KEY}.json"

if not FIGMA_TOKEN:
    print("Error: FIGMA_TOKEN environment variable is missing.", file=sys.stderr)
    sys.exit(1)

def main():
    if os.path.exists(CACHE_PATH):
        print(f"Loading data from local path: {CACHE_PATH}")
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        headers = {"X-Figma-Token": FIGMA_TOKEN}
        url = f"https://api.figma.com/v1/files/{FILE_KEY}"

        print("Fetching data from Figma API...")
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            print(f"Error: HTTP {response.status_code}")
            sys.exit(1)

        data = response.json()
        with open(f"../figma/{FILE_KEY}.json", "w", encoding="utf-8") as f:
            json.dump(response.json(), f, indent=2)

    print(f"EXTRACTING DATA!")
    extract_and_save_colors(data)
    extract_and_save_shapes(data)
    extract_and_save_typography(data)
    extract_and_save_spacing(data)
    extract_and_save_base(data)
    extract_and_save_components(data)


def extract_and_save_colors(data: dict) -> None:
    # 1. Parse the root styles object and filter for FILL types
    root_styles = data.get("styles", {})
    valid_fill_styles = {
        style_id: meta.get("name", "")
        for style_id, meta in root_styles.items()
        if meta.get("styleType") == "FILL"
    }

    extracted_colors = {}

    # 2. Flat iterative tree traversal using a stack (no nested functions)
    nodes_stack = [data["document"]]

    while nodes_stack:
        node = nodes_stack.pop()

        node_styles = node.get("styles", {})
        fill_style_id = node_styles.get("fill")

        if fill_style_id and fill_style_id in valid_fill_styles:
            if "fills" in node:
                for fill in node["fills"]:
                    if fill.get("type") == "SOLID" and "color" in fill:
                        c = fill["color"]
                        r = int(c.get("r", 0) * 255)
                        g = int(c.get("g", 0) * 255)
                        b = int(c.get("b", 0) * 255)
                        hex_value = f"#{r:02x}{g:02x}{b:02x}"

                        raw_style_name = valid_fill_styles[fill_style_id]
                        if raw_style_name:
                            clean_name = raw_style_name.lower().replace("/", "-").replace(" ", "")
                            var_name = f"--{clean_name}"
                            extracted_colors[var_name] = hex_value

        # Push children to stack to continue traversal
        if "children" in node:
            nodes_stack.extend(node["children"])

    # 3. Output definition and save
    output_path = f"../resources/css/colors/{FILE_KEY}.css"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(":root {\n")
        for var_name, hex_value in sorted(extracted_colors.items()):
            f.write(f"  {var_name}: {hex_value};\n")
        f.write("}\n")

def extract_and_save_shapes(data: dict) -> None:
    # 1. Parse root styles and filter strictly for EFFECT types (shadows/blurs)
    root_styles = data.get("styles", {})
    valid_effect_styles = {
        style_id: meta.get("name", "")
        for style_id, meta in root_styles.items()
        if meta.get("styleType") == "EFFECT"
    }

    extracted_shapes = {}

    # 2. Initialize flat stack for iterative tree traversal (no nested functions)
    nodes_stack = [data["document"]]

    while nodes_stack:
        node = nodes_stack.pop()

        node_styles = node.get("styles", {})
        effect_style_id = node_styles.get("effect")

        # 3. Extract shadow properties using the official style names from the root
        if effect_style_id and effect_style_id in valid_effect_styles:
            effects = node.get("effects", [])
            shadow_list = []

            for fx in effects:
                if fx.get("visible", True) and fx.get("type") in ["DROP_SHADOW", "INNER_SHADOW"]:
                    offset = fx.get("offset", {"x": 0, "y": 0})
                    radius = fx.get("radius", 0)
                    c = fx.get("color", {"r": 0, "g": 0, "b": 0, "a": 1})

                    r = int(c.get("r", 0) * 255)
                    g = int(c.get("g", 0) * 255)
                    b = int(c.get("b", 0) * 255)
                    a = round(c.get("a", 1.0), 2)

                    inset = "inset " if fx["type"] == "INNER_SHADOW" else ""
                    shadow_list.append(f"{inset}{offset['x']}px {offset['y']}px {radius}px rgba({r}, {g}, {b}, {a})")

            if shadow_list:
                raw_style_name = valid_effect_styles[effect_style_id]
                clean_name = raw_style_name.lower().replace("/", "-").replace(" ", "")
                extracted_shapes[f"--{clean_name}"] = ", ".join(shadow_list)

        # 4. Extract corner radius mapped semantically to clean component/node names
        if "cornerRadius" in node:
            raw_node_name = node.get("name", "")
            # CRITICAL: Filter out Figma variant property strings (containing '=') and layout noise
            if raw_node_name and "=" not in raw_node_name:
                if not any(x in raw_node_name.lower() for x in ["frame", "wrapper", "container", "group"]):
                    clean_radius_name = raw_node_name.lower().replace("/", "-").replace(" ", "")
                    extracted_shapes[f"--{clean_radius_name}-radius"] = f"{int(node['cornerRadius'])}px"

        # 5. Push children to stack to continue flat traversal
        if "children" in node:
            nodes_stack.extend(node["children"])

    # 6. Ensure the target directory exists and write the combined semantic shapes
    output_path = f"../resources/css/shapes/{FILE_KEY}.css"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(":root {\n")
        for var_name, value in sorted(extracted_shapes.items()):
            f.write(f"  {var_name}: {value};\n")
        f.write("}\n")

def extract_and_save_typography(data: dict) -> None:
    # 1. Parse root styles and filter strictly for TEXT types
    root_styles = data.get("styles", {})
    valid_text_styles = {
        style_id: meta.get("name", "")
        for style_id, meta in root_styles.items()
        if meta.get("styleType") == "TEXT"
    }

    extracted_typography = {}

    # 2. Initialize flat stack for iterative tree traversal (no nested functions)
    nodes_stack = [data["document"]]

    while nodes_stack:
        node = nodes_stack.pop()

        node_styles = node.get("styles", {})
        text_style_id = node_styles.get("text")

        # 3. Extract typography metrics if the node is linked to a valid root style
        if text_style_id and text_style_id in valid_text_styles:
            font_style = node.get("style", {})
            raw_style_name = valid_text_styles[text_style_id]

            # CRITICAL: Filter out Figma variant property strings (containing '=')
            if raw_style_name and "=" not in raw_style_name:

                # 4. Smart name cleanup to eliminate redundancy and designer noise
                # Split the raw name into individual words by normalizing separators
                words = raw_style_name.lower().replace("/", " ").replace("-", " ").replace("_", " ").split()

                # Words that clog the design system without adding semantic value
                noise_words = {"web", "desktop", "heading"}

                clean_tokens = []
                for word in words:
                    if word in noise_words:
                        continue

                    # Deduplicate repeated structural words (e.g., preventing "body-regular-body1")
                    if word not in clean_tokens:
                        # Base word deduplication check (e.g., if 'body' is already in, skip 'body1')
                        if any(token for token in clean_tokens if token.startswith("body") and word.startswith("body")):
                            continue
                        clean_tokens.append(word)

                # Reconstruct a clean kebab-case variable prefix
                clean_name = "-".join(clean_tokens)
                if not clean_name:
                    clean_name = "text-style"

                font_family = font_style.get("fontFamily")
                font_size = font_style.get("fontSize")
                font_weight = font_style.get("fontWeight")
                line_height = font_style.get("lineHeightPx")

                if font_family and font_size and font_weight:
                    size_px = f"{int(round(font_size))}px"
                    weight_val = str(int(font_weight))
                    lh_px = f"{int(round(line_height))}px" if line_height else "normal"

                    # Store clean atomized properties
                    extracted_typography[f"--{clean_name}-font-family"] = f"'{font_family}', sans-serif"
                    extracted_typography[f"--{clean_name}-font-size"] = size_px
                    extracted_typography[f"--{clean_name}-font-weight"] = weight_val
                    extracted_typography[f"--{clean_name}-line-height"] = lh_px

        # 5. Push children to stack to continue flat traversal
        if "children" in node:
            nodes_stack.extend(node["children"])

    # 6. Ensure the target directory exists and write the formatted typography variables
    output_path = f"../resources/css/typography/{FILE_KEY}.css"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(":root {\n")
        for var_name, value in sorted(extracted_typography.items()):
            f.write(f"  {var_name}: {value};\n")
        f.write("}\n")

def extract_and_save_spacing(data: dict) -> None:
    extracted_spacing = {}

    # 1. Initialize flat stack for iterative tree traversal (no nested functions)
    nodes_stack = [data["document"]]

    while nodes_stack:
        node = nodes_stack.pop()

        raw_node_name = node.get("name", "")

        # 2. CRITICAL: Filter out Figma variant property strings (containing '=') and layout noise
        if raw_node_name and "=" not in raw_node_name:
            if not any(x in raw_node_name.lower() for x in ["frame", "wrapper", "container", "group"]):

                # 3. Strict character sanitization for valid CSS variable syntax
                # Convert spaces and slashes to dashes, lowercase everything
                clean_name = raw_node_name.lower().replace("/", "-").replace(" ", "-")
                # Strip out any character that is NOT a-z, 0-9, dash, or underscore (removes apostrophes, quotes, etc.)
                clean_name = re.sub(r'[^a-z0-9\-_]', '', clean_name)
                # Collapse multiple consecutive dashes and trim edges
                clean_name = re.sub(r'-+', '-', clean_name).strip('-')

                if not clean_name:
                    if "children" in node:
                        nodes_stack.extend(node["children"])
                    continue

                # 4. Extract Auto Layout item spacing (Gap)
                item_spacing = node.get("itemSpacing")
                if item_spacing is not None and item_spacing > 0:
                    extracted_spacing[f"--{clean_name}-gap"] = f"{int(item_spacing)}px"

                # 5. Extract internal paddings cleanly
                p_top = int(node.get("paddingTop", 0))
                p_bottom = int(node.get("paddingBottom", 0))
                p_left = int(node.get("paddingLeft", 0))
                p_right = int(node.get("paddingRight", 0))

                # Smart shorthand composition for padding variables
                if p_top == p_bottom == p_left == p_right and p_top > 0:
                    extracted_spacing[f"--{clean_name}-padding"] = f"{p_top}px"
                else:
                    # Handle vertical axis pairing
                    if p_top == p_bottom and p_top > 0:
                        extracted_spacing[f"--{clean_name}-padding-y"] = f"{p_top}px"
                    else:
                        if p_top > 0:
                            extracted_spacing[f"--{clean_name}-padding-top"] = f"{p_top}px"
                        if p_bottom > 0:
                            extracted_spacing[f"--{clean_name}-padding-bottom"] = f"{p_bottom}px"

                    # Handle horizontal axis pairing
                    if p_left == p_right and p_left > 0:
                        extracted_spacing[f"--{clean_name}-padding-x"] = f"{p_left}px"
                    else:
                        if p_left > 0:
                            extracted_spacing[f"--{clean_name}-padding-left"] = f"{p_left}px"
                        if p_right > 0:
                            extracted_spacing[f"--{clean_name}-padding-right"] = f"{p_right}px"

        # 6. Push children to stack to continue flat traversal
        if "children" in node:
            nodes_stack.extend(node["children"])

    # 7. Ensure the target directory exists and write the formatted spacing variables
    output_path = f"../resources/css/spacing/{FILE_KEY}.css"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(":root {\n")
        for var_name, value in sorted(extracted_spacing.items()):
            f.write(f"  {var_name}: {value};\n")
        f.write("}\n")

def extract_and_save_base(data: dict) -> None:
    # 1. Parse root styles strictly to index typography naming
    root_styles = data.get("styles", {})
    valid_text_styles = {
        style_id: meta.get("name", "").lower()
        for style_id, meta in root_styles.items()
        if meta.get("styleType") == "TEXT"
    }

    base_dir = "../resources/css/base"
    os.makedirs(base_dir, exist_ok=True)

    reset_path = f"{base_dir}/{FILE_KEY}_reset.css"
    core_path = f"{base_dir}/{FILE_KEY}_core.css"

    # 2. Write standard clean production reset.css
    reset_content = (
        "*, *::before, *::after {\n"
        "  box-sizing: border-box;\n"
        "}\n\n"
        "body, h1, h2, h3, h4, p, figure, blockquote, dl, dd {\n"
        "  margin: 0;\n"
        "  padding: 0;\n"
        "}\n\n"
        "ul[class], ol[class] {\n"
        "  list-style: none;\n"
        "}\n\n"
        "img, picture {\n"
        "  max-width: 100%;\n"
        "  display: block;\n"
        "}\n\n"
        "input, button, textarea, select {\n"
        "  font: inherit;\n"
        "}\n"
    )
    with open(reset_path, "w", encoding="utf-8") as f:
        f.write(reset_content)

    # 3. Initialize mapping structure for native HTML element injections
    canvas_bg_hex = "#ffffff"
    html_tags_css = {
        "body": [],
        "h1": [],
        "h2": [],
        "h3": [],
        "h4": [],
        "p": []
    }

    processed_tags = set()
    nodes_stack = [data["document"]]

    # 4. Flat loop for tree traversal
    while nodes_stack:
        node = nodes_stack.pop()
        ntype = node.get("type", "")

        if ntype == "CANVAS" and "backgroundColor" in node:
            bg = node["backgroundColor"]
            r = int(bg.get("r", 1) * 255)
            g = int(bg.get("g", 1) * 255)
            b = int(bg.get("b", 1) * 255)
            canvas_bg_hex = f"#{r:02x}{g:02x}{b:02x}"

        node_styles = node.get("styles", {})
        text_style_id = node_styles.get("text")

        # Smart routing: map Figma style tokens straight to standard HTML elements
        if text_style_id and text_style_id in valid_text_styles:
            style_name = valid_text_styles[text_style_id]
            font_style = node.get("style", {})

            target_tag = None
            if "headline 1" in style_name or "headline1" in style_name:
                target_tag = "h1"
            elif "headline 2" in style_name or "headline2" in style_name:
                target_tag = "h2"
            elif "headline 3" in style_name or "headline3" in style_name:
                target_tag = "h3"
            elif "headline 4" in style_name or "headline4" in style_name:
                target_tag = "h4"
            elif "body 1" in style_name or "body1" in style_name:
                target_tag = "body"
            elif "body 2" in style_name or "body2" in style_name:
                target_tag = "p"

            if target_tag and target_tag not in processed_tags:
                font_family = font_style.get("fontFamily")
                font_size = font_style.get("fontSize")
                font_weight = font_style.get("fontWeight")
                line_height = font_style.get("lineHeightPx")

                if font_family and font_size and font_weight:
                    processed_tags.add(target_tag)
                    rules = [
                        f"  font-family: '{font_family}', sans-serif;",
                        f"  font-size: {int(round(font_size))}px;",
                        f"  font-weight: {int(font_weight)};"
                    ]
                    if line_height:
                        rules.append(f"  line-height: {int(round(line_height))}px;")
                    html_tags_css[target_tag] = rules

        if "children" in node:
            nodes_stack.extend(node["children"])

    # 5. Assemble and write the fully semantic core.css file
    with open(core_path, "w", encoding="utf-8") as f:
        f.write("html {\n  scroll-behavior: smooth;\n}\n\n")

        # Build master body tag styles
        f.write("body {\n")
        f.write(f"  background-color: {canvas_bg_hex};\n")
        if html_tags_css["body"]:
            for rule in html_tags_css["body"]:
                f.write(f"{rule}\n")
        else:
            f.write("  font-family: sans-serif;\n")
        f.write("  text-rendering: optimizeLegibility;\n")
        f.write("  -webkit-font-smoothing: antialiased;\n")
        f.write("}\n\n")

        # Inject global headings and text structural configurations
        for tag in ["h1", "h2", "h3", "h4", "p"]:
            if html_tags_css[tag]:
                # CRITICAL FIX: Properly escaped double braces for valid f-string literal output
                f.write(f"{tag} {{\n")
                for rule in html_tags_css[tag]:
                    f.write(f"{rule}\n")
                f.write("}\n\n")

        f.write("a {\n  text-decoration: none;\n  color: inherit;\n}\n")

def extract_and_save_components(data: dict) -> None:
    # 1. Initialize lists for structured routing
    component_files = {
        "buttons": [],
        "cards": [],
        "navbar": [],
        "forms": []
    }

    processed_skeletons = set()
    nodes_stack = [data["document"]]

    # 2. Flat loop for iterative tree traversal (no nested functions)
    while nodes_stack:
        node = nodes_stack.pop()
        ntype = node.get("type", "")

        # Target structural layout nodes: Components, Instances, and standard Frames
        if ntype in ["COMPONENT", "INSTANCE", "FRAME"]:
            raw_name = node.get("name", "")

            # Skip variants containing '=' and generic designer wrapper defaults
            if raw_name and "=" not in raw_name:
                lower_name = raw_name.lower()
                if not any(x in lower_name for x in ["frame ", "group ", "text", "vector", "image", "layer"]):

                    # 3. Strict CSS selector sanitization
                    clean_name = lower_name.replace("/", "-").replace(" ", "-")
                    clean_name = re.sub(r'[^a-z0-9\-_]', '', clean_name)
                    clean_name = re.sub(r'-+', '-', clean_name)

                    # CRITICAL FIX: Strip leading numbers and dashes to ensure valid CSS syntax
                    clean_name = re.sub(r'^\d+[\-_]*', '', clean_name).strip('-')

                    if clean_name and clean_name not in processed_skeletons:
                        # Extract layout mode to confirm it's an Auto Layout container
                        layout_mode = node.get("layoutMode")

                        if layout_mode in ["HORIZONTAL", "VERTICAL"]:
                            processed_skeletons.add(clean_name)

                            css_rules = []
                            css_rules.append(f".{clean_name} {{")
                            css_rules.append("  display: flex;")

                            if layout_mode == "HORIZONTAL":
                                css_rules.append("  flex-direction: row;")
                            else:
                                css_rules.append("  flex-direction: column;")

                            item_spacing = node.get("itemSpacing")
                            if item_spacing and item_spacing > 0:
                                css_rules.append(f"  gap: {int(item_spacing)}px;")

                            # Extract interior padding metrics
                            p_top = int(node.get("paddingTop", 0))
                            p_bottom = int(node.get("paddingBottom", 0))
                            p_left = int(node.get("paddingLeft", 0))
                            p_right = int(node.get("paddingRight", 0))

                            if p_top > 0 or p_bottom > 0 or p_left > 0 or p_right > 0:
                                css_rules.append(f"  padding: {p_top}px {p_right}px {p_bottom}px {p_left}px;")

                            css_rules.append("}\n")

                            # 4. Router logic: accurately classify components based on clean names
                            target_file = None

                            if any(x in clean_name for x in ["card", "pricing", "testimonial", "member", "association", "organizatio"]):
                                target_file = "cards"
                            elif any(x in clean_name for x in ["nav", "header", "menu", "footer", "client", "hero"]):
                                target_file = "navbar"
                            elif any(x in clean_name for x in ["form", "input", "field", "textarea", "search"]):
                                target_file = "forms"
                            elif any(x in clean_name for x in ["btn", "button", "link"]):
                                target_file = "buttons"

                            if target_file:
                                component_files[target_file].extend(css_rules)

        # Push children to continue flat traversal
        if "children" in node:
            nodes_stack.extend(node["children"])

    # 5. Write the generated code blocks into separate production CSS assets
    components_dir = "../resources/css/components"
    os.makedirs(components_dir, exist_ok=True)

    for filename, lines in component_files.items():
        actual_name = "navbar.html.css" if filename == "navbar" else f"{filename}.css"
        output_path = f"{components_dir}/{FILE_KEY}_{actual_name}"

        with open(output_path, "w", encoding="utf-8") as f:
            if lines:
                f.write("\n".join(lines))
            else:
                f.write("/* No semantic auto-layout components found for this category */\n")

if __name__ == "__main__":
    main()