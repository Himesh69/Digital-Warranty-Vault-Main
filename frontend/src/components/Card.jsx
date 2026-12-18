import React from 'react';
import { cn } from "../utils/utils";

export default function Card({ className, children, ...props }) {
    return (
        <div className={cn("bg-white dark:bg-gray-950 rounded-xl shadow-sm border border-gray-100 dark:border-gray-800 p-6 hover:shadow-md transition-shadow duration-200", className)} {...props}>
            {children}
        </div>
    );
}
