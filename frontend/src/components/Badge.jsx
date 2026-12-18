import React from 'react';
import { cn } from "../utils/utils";

export function Badge({ variant = "default", className, ...props }) {
    return (
        <span
            className={cn(
                "inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
                {
                    "bg-primary-100 dark:bg-primary-900/30 text-primary-800 dark:text-primary-200": variant === "default",
                    "bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-200": variant === "success" || variant === "Active",
                    "bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-200": variant === "warning" || variant === "Expiring Soon",
                    "bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-200": variant === "destructive" || variant === "Expired",
                },
                className
            )}
            {...props}
        />
    );
}
