"use client";
import { lazy, Suspense, useState } from "react";
import { createPortal } from "react-dom";
import { isStudioCar } from "@/lib/spec-builds/paint";
import { Button } from "@/components/ui";
const Studio = lazy(() => import("./LiveryStudio"));
export function StudioButton({ car }: { car: string | undefined }) {
  const [open, setOpen] = useState(false);
  if (!isStudioCar(car)) return null;
  return (
    <>
      <Button size="sm" variant="secondary" onClick={() => setOpen(true)}>
        Livery studio
      </Button>
      {open &&
        createPortal(
          <Suspense fallback={<span role="status">Opening livery studio…</span>}>
            <Studio car={car} close={() => setOpen(false)} />
          </Suspense>,
          document.body,
        )}
    </>
  );
}
