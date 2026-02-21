import React from "react";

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

export function Renderer({ spec, registry }: { spec: Spec; registry: Registry }) {
  function renderElement(id: string): React.ReactNode {
    const el = spec.elements[id];
    if (!el) return null;
    const Comp = registry[el.type];
    if (!Comp) return <div>Unknown: {el.type}</div>;
    const childNodes = el.children?.map(renderElement);
    return <Comp key={id} {...(el.props || {})}>{childNodes}</Comp>;
  }
  return <>{renderElement(spec.root)}</>;
}
