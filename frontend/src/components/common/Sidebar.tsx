
import { NavLink } from 'react-router'
import {
  LayoutDashboard,
  Package,
  Users,
  MapPin,
  Truck,
  History,
  MessageSquare,
  UserRound,
} from 'lucide-react'

import type { UserRole } from '../../types/auth'

interface SidebarProps {
  role: UserRole
}

const navigation = {
  MANAGER: [
    { label: 'Dashboard', path: '/manager', icon: LayoutDashboard },
    { label: 'Clients', path: '/manager/clients', icon: Users },
    { label: 'Livreurs', path: '/manager/deliveries', icon: Truck },
    { label: 'Zones', path: '/manager/zones', icon: MapPin },
    { label: 'Colis', path: '/manager/packages', icon: Package },
    { label: 'Destinataires', path: '/manager/recipients', icon: Users },
    { label: 'Historique', path: '/manager/history', icon: History },
    { label: 'Chatbot', path: '/manager/chatbot', icon: MessageSquare },
  ],
  DELIVERY: [
    { label: 'Dashboard', path: '/delivery', icon: LayoutDashboard },
    { label: 'Mes livraisons', path: '/delivery/packages', icon: Package },
    { label: 'Historique', path: '/delivery/history', icon: History },
    { label: 'Chatbot', path: '/delivery/chatbot', icon: MessageSquare },
  ],
  CLIENT: [
    { label: 'Dashboard', path: '/client', icon: LayoutDashboard },
    { label: 'Mon profil', path: '/client/profile', icon: UserRound },
    { label: 'Mes colis', path: '/client/packages', icon: Package },
    { label: 'Destinataires', path: '/client/recipients', icon: Users },
    { label: 'Historique', path: '/client/history', icon: History },
    { label: 'Chatbot', path: '/client/chatbot', icon: MessageSquare },
  ],
}

const Sidebar = ({ role }: SidebarProps) => {
  const menuItems = navigation[role]

  return (
    <aside className="flex min-h-screen w-64 flex-col border-r border-slate-200 bg-white">
      <div className="border-b border-slate-200 px-6 py-5">
        <h1 className="text-2xl font-bold text-blue-700">
          SmartLogi
        </h1>

        <p className="mt-1 text-xs text-slate-500">
          Delivery Management System
        </p>
      </div>

      <nav className="flex-1 space-y-2 px-3 py-6">
        {menuItems.map((item) => {
          const Icon = item.icon

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`
              }
            >
              <Icon size={19} />
              <span>{item.label}</span>
            </NavLink>
          )
        })}
      </nav>

      <div className="border-t border-slate-200 px-6 py-4">
        <p className="text-xs text-slate-400">
          SmartLogi © 2026
        </p>
      </div>
    </aside>
  )
}

export default Sidebar
