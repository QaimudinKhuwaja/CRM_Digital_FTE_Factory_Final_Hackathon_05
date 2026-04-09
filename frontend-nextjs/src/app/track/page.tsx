import Navbar from '@/components/Navbar'
import Footer from '@/components/Footer'
import TrackTicket from '@/components/TrackTicket'

export default function TrackPage() {
  return (
    <main className="min-h-screen bg-gray-50">
      <Navbar />
      <TrackTicket />
      <Footer />
    </main>
  )
}
