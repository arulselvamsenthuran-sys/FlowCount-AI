// Adapted from the shadcn/ui Button pattern.
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
const styles = cva(
  "inline-flex justify-center items-center gap-2 rounded-lg px-4 h-10 font-semibold transition-colors disabled:opacity-50 disabled:cursor-not-allowed",
  {
    variants: {
      variant: {
        default: "bg-blue-600 hover:enabled:bg-blue-500 text-white",
        outline: "border border-slate-700 hover:enabled:bg-slate-800",
        ghost: "px-2 text-slate-300 hover:enabled:text-white",
      },
    },
    defaultVariants: { variant: "default" },
  },
);
export function Button({
  asChild,
  variant,
  className,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof styles> & { asChild?: boolean }) {
  const Tag = asChild ? Slot : "button";
  return (
    <Tag className={twMerge(clsx(styles({ variant }), className))} {...props} />
  );
}
