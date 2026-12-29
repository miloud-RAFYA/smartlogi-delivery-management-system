import {
  Package,
  Users,
  Truck,
  MapPin,
} from 'lucide-react'

const statistics = [
  {
    label: 'Total des clients',
    value: 'Gestion des clients',
    icon: Users,
  },
  {
    label: 'Total des livreurs',
    value: 'Gestion des livreurs',
    icon: Truck,
  },
  {
    label: 'Colis',
    value: 'Gestion des colis',
    icon: Package,
  },
  {
    label: 'Zones',
    value: 'Gestion des zones',
    icon: MapPin,
  },
]

const ManagerDashboard = () => {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">
          Tableau de bord
        </h1>
        <p className="mt-2 text-slate-500">
          Bienvenue dans votre espace de gestion logistique.
        </p>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {statistics.map((item) => {
          const Icon = item.icon

          return (
            <div
              key={item.label}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <div className="mb-4 flex items-center justify-between">
                <p className="text-sm font-medium text-slate-500">
                  {item.label}
                </p>

                <Icon size={22} className="text-blue-600" />
              </div>

              <p className="text-lg font-semibold text-slate-800">
                {item.value}
              </p>
            </div>
          )
        })}
      </div>

      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <h2 className="text-lg font-semibold text-slate-800">
          Vue globale
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          Les statistiques opérationnelles seront connectées
          aux données de l'API SmartLogi.
        </p>
      </section>
    </div>
  )
}

export default ManagerDashboard