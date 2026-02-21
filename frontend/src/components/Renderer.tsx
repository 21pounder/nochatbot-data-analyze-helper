import React, { useState, useEffect } from "react";

export interface SpecElement {
  type: string;
  props?: Record<string, any>;
  children?: string[];
}

export interface Spec {
  root: string;
  elements: Record<string, SpecElement>;
}

type Registry = Record<string, React.ComponentType<any>>;

function collectOrder(id: string, elements: Record<string, SpecElement>): string[] {
  const el = elements[id];
  if (!el) return [];
  const result = [id];
  el.children?.forEach((c) => result.push(...collectOrder(c, elements)));
  return result;
}

export function Renderer({ spec, registry, animate = false }: { spec: Spec; registry: Registry; animate?: boolean }) {
  const allIds = collectOrder(spec.root, spec.elements);
  const [visibleSet, setVisibleSet] = useState<Set<string>>(animate ? new Set() : new Set(allIds));

  useEffect(() => {
    if (!animate) { setVisibleSet(new Set(allIds)); return; }
    setVisibleSet(new Set());
    const timers: ReturnType<typeof setTimeout>[] = [];
    allIds.forEach((id, i) => {
      timers.push(setTimeout(() => setVisibleSet((prev) => new Set([...prev, id])), i * 350));
    });
    return () => timers.forEach(clearTimeout);
  }, [spec, animate]);

  function renderElement(id: string): React.ReactNode {
    const el = spec.elements[id];
    if (!el || !visibleSet.has(id)) return null;
    const Comp = registry[el.type];
    if (!Comp) return null;
    const childNodes = el.children?.map(renderElement);
    return (
      <div key={id} className="spec-el-enter">
        <Comp {...(el.props || {})}>{childNodes}</Comp>
      </div>
    );
  }

  return <>{renderElement(spec.root)}</>;
}
