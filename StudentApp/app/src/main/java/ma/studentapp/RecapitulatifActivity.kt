package ma.studentapp

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.widget.Button
import android.widget.TextView

class RecapitulatifActivity : Activity() {
    companion object {
        const val EXTRA_NAME = "profile_name"; const val EXTRA_EMAIL = "profile_email"; const val EXTRA_MAJOR = "profile_major"
        const val EXTRA_MODE = "profile_mode"; const val EXTRA_SCHOLARSHIP = "profile_scholarship"; const val EXTRA_CLUB = "profile_club"; const val EXTRA_ABSENCES = "profile_absences"
    }
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_recapitulatif)
        findViewById<TextView>(R.id.text_nom).text = intent.getStringExtra(EXTRA_NAME).orEmpty()
        findViewById<TextView>(R.id.text_email).text = intent.getStringExtra(EXTRA_EMAIL).orEmpty()
        findViewById<TextView>(R.id.text_filiere).text = intent.getStringExtra(EXTRA_MAJOR).orEmpty()
        findViewById<TextView>(R.id.text_mode).text = intent.getStringExtra(EXTRA_MODE).orEmpty()
        findViewById<TextView>(R.id.text_boursier).text = intent.getStringExtra(EXTRA_SCHOLARSHIP).orEmpty()
        findViewById<TextView>(R.id.text_club).text = intent.getStringExtra(EXTRA_CLUB).orEmpty()
        val absences = intent.getIntExtra(EXTRA_ABSENCES, 0)
        findViewById<TextView>(R.id.text_absences).text = absences.toString()
        findViewById<TextView>(R.id.text_total).text = getString(R.string.total_absences, absences)
        findViewById<Button>(R.id.btn_retour_accueil).setOnClickListener {
            startActivity(Intent(this, AccueilActivity::class.java).apply { flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP })
            finish()
        }
    }
}
