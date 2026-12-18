import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Package, AlertCircle, XCircle } from 'lucide-react';

export default function NotificationItem({ notification, onMarkAsRead }) {
    const navigate = useNavigate();

    const getIcon = () => {
        const type = notification.notification_type;
        if (type === 'expired') {
            return <XCircle className="h-5 w-5 text-red-500 dark:text-red-400" />;
        } else if (type === '3_days' || type === '2_days' || type === '1_day') {
            return <AlertCircle className="h-5 w-5 text-orange-500 dark:text-orange-400" />;
        } else {
            return <Package className="h-5 w-5 text-blue-500 dark:text-blue-400" />;
        }
    };

    const handleClick = () => {
        if (!notification.is_read) {
            onMarkAsRead(notification.id);
        }
        navigate(`/dashboard/warranties/${notification.warranty_id}`);
    };

    return (
        <div
            onClick={handleClick}
            className={`p-4 hover:bg-gray-50 dark:hover:bg-gray-800 cursor-pointer transition-colors border-b border-gray-100 dark:border-gray-800 ${!notification.is_read ? 'bg-blue-50/50 dark:bg-blue-900/20' : ''}`}
        >
            <div className="flex items-start gap-3">
                <div className="flex-shrink-0 mt-0.5">
                    {getIcon()}
                </div>
                <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                        <p className={`text-sm font-medium text-gray-900 dark:text-white ${!notification.is_read ? 'font-semibold' : ''}`}>
                            {notification.title}
                        </p>
                        {!notification.is_read && (
                            <span className="flex-shrink-0 h-2 w-2 rounded-full bg-primary-600 mt-1.5"></span>
                        )}
                    </div>
                    <p className="text-sm text-gray-600 dark:text-gray-400 mt-1 line-clamp-2">
                        {notification.message}
                    </p>
                    <div className="flex items-center gap-2 mt-2">
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                            {notification.time_ago}
                        </span>
                        <span className="text-xs text-gray-400 dark:text-gray-500">•</span>
                        <span className="text-xs text-gray-500 dark:text-gray-400">
                            {notification.warranty_product_name}
                        </span>
                    </div>
                </div>
            </div>
        </div>
    );
}