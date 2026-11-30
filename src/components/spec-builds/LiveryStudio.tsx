"use client";
import { useRef, useState, useSyncExternalStore } from "react";
import { carById } from "@/lib/cars/car-registry";
import {
  blankPaint,
  MAX_DESIGN_FILE,
  parsePaint,
  templates,
  type Paint,
  type StudioCar,
} from "@/lib/spec-builds/paint";
import {
  activePaint,
  collection,
  deletePaint,
  factoryPaint,
  savePaint,
  subscribePaint,
} from "@/lib/spec-builds/paint-store";
import { normalizeArtwork } from "@/lib/spec-builds/paint-atlas";
import PaintPreview from "./PaintPreview";
import "./studio.css";

export default function LiveryStudio({ car, close }: { car: StudioCar; close: () => void }) {
  const lib = useSyncExternalStore(subscribePaint, collection, collection);
  const [draft, setDraft] = useState<Paint>(() => activePaint(car) ?? blankPaint(car));
  const [notice, setNotice] = useState(""),
    [busy, setBusy] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const revision = useRef(0);
  const change = (key: keyof Paint, value: string) => {
    setDraft((d) => ({ ...d, [key]: value }));
    setNotice("");
    setConfirmDelete(false);
  };
  const replace = (p: Paint) => {
    revision.current++;
    setDraft(p);
    setConfirmDelete(false);
    setNotice("");
  };
  const update = (fn: () => void, message: string) => {
    try {
      fn();
      setNotice(message);
    } catch (e) {
      setNotice((e as Error).message);
    }
  };
  const select = lib.designs.filter((p) => p.car === car);
  async function fileInput(file: File | undefined, kind: "image" | "design") {
    if (!file) return;
    const op = ++revision.current;
    setBusy(true);
    try {
      if (kind === "image") {
        const artwork = await normalizeArtwork(file);
        if (revision.current === op) change("artwork", artwork);
      } else {
        if (file.size > MAX_DESIGN_FILE) throw new Error("Choose a Spec Builds livery JSON file under 26 KB.");
        const p = parsePaint(JSON.parse(await file.text()));
        if (!p || p.car !== car) throw new Error("Choose a valid livery for " + carById(car).title + ".");
        if (p.artwork) {
          const img = new Image();
          img.src = p.artwork;
          await img.decode();
          if (Math.max(img.naturalWidth, img.naturalHeight) > 384)
            throw new Error("Imported artwork exceeds 384 pixels.");
        }
        if (revision.current === op) {
          replace({ ...p, id: crypto.randomUUID() });
          setNotice("Imported. Save to add it to your garage.");
        }
      }
    } catch (e) {
      setNotice(e instanceof SyntaxError ? "This file does not contain a livery." : (e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function exportDesign() {
    if (!parsePaint(draft)) {
      setNotice("Enter a design name and a valid racing number before exporting.");
      return;
    }
    const url = URL.createObjectURL(new Blob([JSON.stringify(draft, null, 2)], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = (draft.title.replace(/[^a-z0-9-]+/gi, "-") || "livery") + ".livery.json";
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  }
  const active = activePaint(car);
  return (
    <dialog
      className="sp-studio"
      aria-label="Livery studio"
      ref={(node) => {
        if (node && !node.open) node.showModal();
      }}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      onKeyDown={(e) => e.stopPropagation()}
      onKeyUp={(e) => e.stopPropagation()}
    >
      <header>
        <div>
          <small>{carById(car).title}</small>
          <h2>Livery studio</h2>
        </div>
        <button type="button" onClick={close} aria-label="Close livery studio">
          Close
        </button>
      </header>
      <div className="sp-columns">
        <section className="sp-display">
          <PaintPreview design={draft} />
          <div className="sp-caption">
            <span>{draft.team || carById(car).title}</span>
            <strong>#{draft.number}</strong>
            <span>Drag to rotate</span>
          </div>
          <label>
            Saved liveries
            <select
              value={select.some((p) => p.id === draft.id) ? draft.id : ""}
              onChange={(e) => replace(select.find((p) => p.id === e.target.value) ?? blankPaint(car))}
            >
              <option value="">New design</option>
              {select.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title}
                  {active?.id === p.id ? " · Equipped" : ""}
                </option>
              ))}
            </select>
          </label>
          <div className="sp-actions">
            <button onClick={() => replace(blankPaint(car))}>New design</button>
            <button onClick={() => update(() => factoryPaint(car), "Factory livery equipped.")}>
              Use factory livery
            </button>
            {select.some((p) => p.id === draft.id) && (
              <button
                onClick={() => {
                  if (!confirmDelete) {
                    setConfirmDelete(true);
                    return;
                  }
                  update(() => {
                    deletePaint(draft.id);
                    replace(blankPaint(car));
                  }, "Design deleted.");
                }}
              >
                {confirmDelete ? "Confirm delete" : "Delete design"}
              </button>
            )}
          </div>
        </section>
        <section className="sp-fields">
          <label>
            Design name
            <input value={draft.title} maxLength={40} onChange={(e) => change("title", e.target.value)} />
          </label>
          <label>
            Template
            <select value={draft.template} onChange={(e) => change("template", e.target.value)}>
              {templates.map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
          </label>
          <div className="sp-palette">
            {(["primary", "secondary", "accent"] as const).map((k) => (
              <label key={k}>
                {k}
                <input type="color" value={draft[k]} onChange={(e) => change(k, e.target.value)} />
              </label>
            ))}
          </div>
          <label>
            Team name
            <input value={draft.team} maxLength={32} onChange={(e) => change("team", e.target.value)} />
          </label>
          <div className="sp-pair">
            <label>
              Driver name
              <input value={draft.driver} maxLength={24} onChange={(e) => change("driver", e.target.value)} />
            </label>
            <label>
              Race number
              <input
                inputMode="numeric"
                maxLength={3}
                value={draft.number}
                onChange={(e) => change("number", e.target.value.replace(/\D/g, ""))}
              />
            </label>
          </div>
          <label>
            Custom artwork <span>PNG, JPEG or WebP · 2048 px · 4 MB</span>
            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              disabled={busy}
              onChange={(e) => {
                void fileInput(e.target.files?.[0], "image");
                e.target.value = "";
              }}
            />
          </label>
          {draft.artwork && <button onClick={() => change("artwork", "")}>Remove artwork</button>}
          <div className="sp-actions">
            <label className="sp-file">
              Import design
              <input
                type="file"
                accept=".json,application/json"
                disabled={busy}
                onChange={(e) => {
                  void fileInput(e.target.files?.[0], "design");
                  e.target.value = "";
                }}
              />
            </label>
            <button onClick={exportDesign}>Export design</button>
          </div>
          <button
            className="sp-save"
            disabled={busy}
            onClick={() => update(() => savePaint(draft), "Saved and equipped.")}
          >
            Save and equip
          </button>
          <p aria-live="polite">{notice}</p>
        </section>
      </div>
    </dialog>
  );
}
