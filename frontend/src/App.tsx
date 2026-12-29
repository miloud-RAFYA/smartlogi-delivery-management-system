import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router'
import ClientProfilePage from './pages/client/ClientProfilePage'
import ClientPackagesPage from './pages/client/ClientPackagesPage'
import ClientHistoryPage from './pages/client/ClientHistoryPage'
import RegisterPage from './pages/auth/RegisterPage'
import DeliveryPackagesPage from './pages/delivery/DeliveryPackagesPage'
import DeliveryHistoryPage from './pages/delivery/DeliveryHistoryPage'
import ChatbotPage from './pages/common/ChatbotPage'
import ManagerRecipientsPage from './pages/manager/ManagerRecipientsPage'
import ManagerPackagesPage from './pages/manager/ManagerPackagesPage'
import ManagerDeliveriesPage from './pages/manager/ManagerDeliveriesPage'
import ManagerZonesPage from './pages/manager/ManagerZonesPage'
import ManagerHistoryPage from './pages/manager/ManagerHistoryPage'

import { useAuth } from './contexts/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'

import LoginPage from './pages/auth/LoginPage'

import ManagerLayout from './layouts/ManagerLayout'
import DeliveryLayout from './layouts/DeliveryLayout'
import ClientLayout from './layouts/ClientLayout'

import ManagerDashboard from './pages/manager/ManagerDashboard'
import DeliveryDashboard from './pages/delivery/DeliveryDashboard'
import ClientDashboard from './pages/client/ClientDashboard'

import ManagerClientsPage from './pages/manager/ManagerClientsPage'
import ClientRecipientsPage from './pages/client/ClientRecipientsPage'

const RoleRedirect = () => {
  const { user, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        Chargement...
      </div>
    )
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  switch (user.role) {
    case 'MANAGER':
      return <Navigate to="/manager" replace />
    case 'DELIVERY':
      return <Navigate to="/delivery" replace />
    case 'CLIENT':
      return <Navigate to="/client" replace />
    default:
      return <Navigate to="/login" replace />
  }
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Espace Manager */}
        <Route element={<ProtectedRoute allowedRoles={['MANAGER']} />}>
          <Route path="/manager" element={<ManagerLayout />}>
            <Route index element={<ManagerDashboard />} />
            <Route path="clients" element={<ManagerClientsPage />} />
            <Route path="deliveries" element={<ManagerDeliveriesPage />} />
            <Route path="zones" element={<ManagerZonesPage />} />
            <Route path="history" element={<ManagerHistoryPage />} />
            <Route path="packages" element={<ManagerPackagesPage />} />
            <Route path="recipients" element={<ManagerRecipientsPage />} />
            <Route path="chatbot" element={<ChatbotPage />} />
          </Route>
        </Route>

      
        {/* Espace Livreur */}
        <Route element={<ProtectedRoute allowedRoles={['DELIVERY']} />}>
          <Route path="/delivery" element={<DeliveryLayout />}>
            <Route index element={<DeliveryDashboard />} />
            <Route path="packages" element={<DeliveryPackagesPage />} />
            <Route path="history" element={<DeliveryHistoryPage />} />
            <Route path="chatbot" element={<ChatbotPage />} />
          </Route>
        </Route>

        {/* Espace Client */}
        <Route element={<ProtectedRoute allowedRoles={['CLIENT']} />}>
          <Route path="/client" element={<ClientLayout />}>
            <Route index element={<ClientDashboard />} />
            <Route path="packages" element={<ClientPackagesPage />} />
            <Route path="recipients" element={<ClientRecipientsPage />} />
            <Route path="history" element={<ClientHistoryPage />} />
            <Route path="profile" element={<ClientProfilePage />} />
            <Route path="chatbot" element={<ChatbotPage />} />
          </Route>
        </Route>


        <Route path="/" element={<RoleRedirect />} />
        <Route path="*" element={<RoleRedirect />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App