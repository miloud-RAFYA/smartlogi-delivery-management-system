import { Outlet } from 'react-router'
import Sidebar from '../components/common/Sidebar'
import Header from '../components/common/Header'

const DeliveryLayout = () => {
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar role="DELIVERY" />

      <div className="flex min-w-0 flex-1 flex-col">
        <Header />

        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

export default DeliveryLayout