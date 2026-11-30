import type { FC } from "react";
import { withBasePath } from "@/lib/base-path";
import { SITE_NAME } from "@/lib/site";
import type { LogoTone } from "./logo/geometry";

export type { LogoTone };

export interface LibreCorsaLogoProps {
  variant?: "full" | "compact" | "mark";
  size?: "sm" | "md" | "lg";
  className?: string;
  subtitle?: string;
  tone?: LogoTone;
}

export interface LibreCorsaMarkProps {
  className?: string;
  title?: string;
  tone?: LogoTone;
  detail?: "auto" | "full" | "small";
}

export const LibreCorsaMark: FC<LibreCorsaMarkProps> = ({ className = "h-10 w-10", title = SITE_NAME }) => (
  <img src={withBasePath("/spec-builds/mark.svg")} width="96" height="96" alt={title} className={className} />
);

const sizes = {
  sm: { mark: "size-8", word: "text-lg", gap: "gap-2" },
  md: { mark: "size-11", word: "text-2xl", gap: "gap-3" },
  lg: { mark: "size-[clamp(2.75rem,8vw,4rem)]", word: "text-[clamp(1.45rem,5vw,2.6rem)]", gap: "gap-3" },
} as const;

export const LibreCorsaLogo: FC<LibreCorsaLogoProps> = ({
  variant = "full", size, className = "", tone = "on-dark", subtitle,
}) => {
  if (variant === "mark") return <LibreCorsaMark className={className || "size-10"} />;
  const style = sizes[size ?? (variant === "compact" ? "sm" : "md")];
  const color = tone === "on-light" ? "text-lc-void" : tone === "mono" ? "text-current" : "text-lc-chalk";
  return (
    <span translate="no" dir="ltr" data-toast-avoid="" className={`inline-flex max-w-full items-center ${style.gap} ${color} ${className}`}>
      <LibreCorsaMark className={`${style.mark} shrink-0`} title="" />
      <span className="min-w-0">
        <span className={`block whitespace-nowrap font-bold leading-none tracking-tight ${style.word}`}>{SITE_NAME}</span>
        {variant === "full" && subtitle && <span className="mt-1 block text-xs">{subtitle}</span>}
      </span>
    </span>
  );
};
