package ma.studentapp

import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Test
import org.junit.runner.RunWith
import org.junit.Assert.assertEquals

@RunWith(AndroidJUnit4::class)
class StudentAppInstrumentedTest {
    @Test fun appPackageIsConfigured() { assertEquals("ma.studentapp", BuildConfig.APPLICATION_ID) }
}
