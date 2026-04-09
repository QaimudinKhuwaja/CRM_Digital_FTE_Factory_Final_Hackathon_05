import Navbar from '@/components/Navbar'
import Footer from '@/components/Footer'
import SupportForm from '@/components/SupportForm'

export default function SupportPage() {
  return (
    <main className="min-h-screen bg-gray-50">
      <Navbar />
      <SupportForm />
      <Footer />
    </main>
  )
}
