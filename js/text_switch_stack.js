import { app } from "../../scripts/app.js";

const MAX_TEXT_SLOTS = 32;

const findWidget = (node, name) => node.widgets?.find((widget) => widget.name === name);

function selectedCount(node) {
    const widget = node.textSwitchCountWidget ?? findWidget(node, "text_count");
    const count = parseInt(widget?.value ?? 1, 10);
    if (Number.isNaN(count)) return 1;
    return Math.max(1, Math.min(MAX_TEXT_SLOTS, count));
}

function updateSlots(node) {
    if (!node.textSwitchWidgetsReady) initWidgetCache(node);

    const count = selectedCount(node);
    const widgets = [];

    if (node.textSwitchAutoCommaWidget) {
        widgets.push(node.textSwitchAutoCommaWidget);
    }

    if (node.textSwitchCountWidget) {
        widgets.push(node.textSwitchCountWidget);
    }

    for (let i = 1; i <= count; i++) {
        const slot = node.textSwitchSlotWidgets?.[i];
        if (!slot) continue;
        widgets.push(slot.enabled, slot.part);
    }

    node.widgets = widgets;

    requestAnimationFrame(() => {
        if (typeof node.computeSize !== "function" || typeof node.setSize !== "function") return;

        const [, height] = node.computeSize();
        node.setSize([node.size[0], height + 20]);
        node.graph?.setDirtyCanvas?.(true, true);
        app.canvas?.setDirty?.(true, true);
    });
}

function initWidgetCache(node) {
    if (node.textSwitchWidgetsReady) return;

    const allWidgets = [...(node.widgets ?? [])];
    node.textSwitchAutoCommaWidget = allWidgets.find((widget) => widget.name === "auto_comma");
    if (node.textSwitchAutoCommaWidget) {
        node.textSwitchAutoCommaWidget.type = "toggle";
        delete node.textSwitchAutoCommaWidget.computeSize;
    }

    node.textSwitchCountWidget = allWidgets.find((widget) => widget.name === "text_count");
    node.textSwitchSlotWidgets = {};

    for (let i = 1; i <= MAX_TEXT_SLOTS; i++) {
        const enabled = allWidgets.find((widget) => widget.name === `enabled_${i}`);
        const part = allWidgets.find((widget) => widget.name === `part_${i}`);
        if (!enabled || !part) continue;

        enabled.type = "toggle";
        delete enabled.computeSize;
        delete part.computeSize;
        node.textSwitchSlotWidgets[i] = { enabled, part };
    }

    node.textSwitchWidgetsReady = true;
}

function installValueWatcher(node, widget) {
    let widgetValue = widget.value;
    let descriptor = Object.getOwnPropertyDescriptor(widget, "value");
    if (!descriptor) {
        descriptor = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(widget), "value");
    }

    Object.defineProperty(widget, "value", {
        configurable: true,
        get() {
            if (descriptor?.get) return descriptor.get.call(widget);
            return widgetValue;
        },
        set(value) {
            if (descriptor?.set) {
                descriptor.set.call(widget, value);
            } else {
                widgetValue = value;
            }

            updateSlots(node);
        },
    });
}

app.registerExtension({
    name: "text_switch_stack.dynamic_widgets",

    nodeCreated(node) {
        if (node.comfyClass !== "TextSwitchStack") return;

        initWidgetCache(node);

        const countWidget = node.textSwitchCountWidget;
        if (countWidget && !countWidget.textSwitchWatcherInstalled) {
            installValueWatcher(node, countWidget);
            countWidget.textSwitchWatcherInstalled = true;
        }

        const originalOnConfigure = node.onConfigure;
        node.onConfigure = function () {
            if (originalOnConfigure) originalOnConfigure.apply(this, arguments);
            setTimeout(() => updateSlots(this), 100);
        };

        setTimeout(() => updateSlots(node), 100);
    },
});
