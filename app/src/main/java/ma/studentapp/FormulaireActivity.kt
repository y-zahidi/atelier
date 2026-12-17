package ma.studentapp

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.widget.*

class FormulaireActivity : Activity() {
    private lateinit var nameInput: EditText
    private lateinit var emailInput: EditText
    private lateinit var major: Spinner
    private lateinit var inPerson: RadioButton
    private lateinit var scholarship: CheckBox
    private lateinit var club: CheckBox
    private lateinit var absencesText: TextView
    private lateinit var totalText: TextView
    private lateinit var resumeText: TextView
    private var absences = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_formulaire)
        nameInput = findViewById(R.id.input_nom)
        emailInput = findViewById(R.id.input_email)
        major = findViewById(R.id.spinner_filiere)
        inPerson = findViewById(R.id.radio_presentiel)
        scholarship = findViewById(R.id.check_boursier)
        club = findViewById(R.id.check_club)
        absencesText = findViewById(R.id.text_absences)
        totalText = findViewById(R.id.text_total)
        resumeText = findViewById(R.id.text_resume)

        major.adapter = ArrayAdapter.createFromResource(this, R.array.filiere_options, android.R.layout.simple_spinner_item).also {
            it.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        }
        findViewById<Button>(R.id.btn_moins).setOnClickListener { if (absences > 0) absences--; updateSummary() }
        findViewById<Button>(R.id.btn_plus).setOnClickListener { absences++; updateSummary() }
        absencesText.setOnLongClickListener { absences = 0; updateSummary(); Toast.makeText(this, "Compteur remis à zéro", Toast.LENGTH_SHORT).show(); true }
        findViewById<Button>(R.id.btn_valider).setOnClickListener { confirmProfile() }
        findViewById<Button>(R.id.btn_retour).setOnClickListener { finish() }
        major.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: android.widget.AdapterView<*>?) = updateSummary()
            override fun onItemSelected(parent: android.widget.AdapterView<*>?, view: android.view.View?, position: Int, id: Long) = updateSummary()
        }
        findViewById<RadioGroup>(R.id.group_mode).setOnCheckedChangeListener { _, _ -> updateSummary() }
        scholarship.setOnCheckedChangeListener { _, _ -> updateSummary() }
        club.setOnCheckedChangeListener { _, _ -> updateSummary() }
        updateSummary()
    }

    private fun updateSummary() {
        absencesText.text = absences.toString()
        totalText.text = getString(R.string.total_absences, absences)
        if (::resumeText.isInitialized && ::major.isInitialized) {
            val mode = if (::inPerson.isInitialized && inPerson.isChecked) "Présentiel" else "À distance"
            resumeText.text = "${major.selectedItem ?: "CI 1"} · $mode · Boursier : ${if (::scholarship.isInitialized && scholarship.isChecked) "Oui" else "Non"} · Club : ${if (::club.isInitialized && club.isChecked) "Oui" else "Non"}"
        }
    }

    private fun confirmProfile() {
        val name = nameInput.text.toString().trim()
        val email = emailInput.text.toString().trim()
        if (name.isEmpty()) { nameInput.error = "Le nom est obligatoire"; Toast.makeText(this, "Veuillez saisir votre nom", Toast.LENGTH_SHORT).show(); return }
        if (email.isEmpty()) { emailInput.error = "L’e-mail est obligatoire"; Toast.makeText(this, "Veuillez saisir votre adresse e-mail", Toast.LENGTH_SHORT).show(); return }
        if (!android.util.Patterns.EMAIL_ADDRESS.matcher(email).matches()) { emailInput.error = "Adresse e-mail invalide"; Toast.makeText(this, "Vérifiez le format de votre e-mail", Toast.LENGTH_SHORT).show(); return }
        val mode = if (inPerson.isChecked) "Présentiel" else "À distance"
        val grant = if (scholarship.isChecked) "Oui" else "Non"
        val clubMember = if (club.isChecked) "Oui" else "Non"
        AlertDialog.Builder(this).setTitle("Confirmer le profil")
            .setMessage("Nom : $name\nE-mail : $email\nFilière : ${major.selectedItem}\nMode : $mode\nBoursier : $grant\nClub informatique : $clubMember\nAbsences : $absences")
            .setNegativeButton("Annuler", null)
            .setPositiveButton("Confirmer") { _, _ ->
                val intent = Intent(this, RecapitulatifActivity::class.java).apply {
                    putExtra(RecapitulatifActivity.EXTRA_NAME, name)
                    putExtra(RecapitulatifActivity.EXTRA_EMAIL, email)
                    putExtra(RecapitulatifActivity.EXTRA_MAJOR, major.selectedItem.toString())
                    putExtra(RecapitulatifActivity.EXTRA_MODE, mode)
                    putExtra(RecapitulatifActivity.EXTRA_SCHOLARSHIP, grant)
                    putExtra(RecapitulatifActivity.EXTRA_CLUB, clubMember)
                    putExtra(RecapitulatifActivity.EXTRA_ABSENCES, absences)
                }
                startActivity(intent)
            }.show()
    }
}
